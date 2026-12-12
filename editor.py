import subprocess
from pathlib import Path

FPS = 30
BASE = ("scale=1280:720:force_original_aspect_ratio=decrease,"
        "pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1")

LOOKS = {
    "ដើម": None,
    "ខ្មៅស": "hue=s=0",
    "ក្តៅ": "colorbalance=rs=0.12:bs=-0.12",
    "ច្បាស់ ស្រស់": "eq=saturation=1.5:contrast=1.1",
    "Vignette": "vignette=PI/4",
}
EFFECTS = ["zoom_in", "zoom_out", "pan_left", "pan_right", "none"]
TRANSITIONS = ["none", "fade", "dissolve", "wipeleft", "slideleft",
               "circleopen", "radial", "pixelize", "zoomin"]


def run(cmd):
    subprocess.run(cmd, check=True)


def image_filter(effect, d):
    n = int(d * FPS)
    pre = ("scale=2560:1440:force_original_aspect_ratio=increase,"
           "crop=2560:1440,")
    cy = "y='ih/2-(ih/zoom/2)'"
    zp = {
        "zoom_in": f"z='min(zoom+0.0015,1.3)':x='iw/2-(iw/zoom/2)':{cy}",
        "zoom_out": f"z='if(eq(on,1),1.3,max(zoom-0.0015,1.0))':x='iw/2-(iw/zoom/2)':{cy}",
        "pan_right": f"z=1.2:x='(iw-iw/zoom)*on/{n}':{cy}",
        "pan_left": f"z=1.2:x='(iw-iw/zoom)*(1-on/{n})':{cy}",
    }
    if effect in zp:
        return pre + f"zoompan={zp[effect]}:d={n}:s=1280x720:fps={FPS},format=yuv420p"
    return BASE + f",fps={FPS},format=yuv420p"


def make_clip(item, i):
    out = f"ed_{i}.mp4"
    enc = ["-c:v", "libx264", "-preset", "veryfast",
           "-pix_fmt", "yuv420p", "-r", str(FPS), "-an", out]
    if item["type"] == "image":
        d = item["duration"]
        run(["ffmpeg", "-y", "-loop", "1", "-i", item["path"],
             "-vf", image_filter(item["effect"], d), "-t", str(d)] + enc)
    else:
        d = item["end"] - item["start"]
        run(["ffmpeg", "-y", "-ss", str(item["start"]), "-t", str(d),
             "-i", item["path"],
             "-vf", BASE + f",fps={FPS},format=yuv420p"] + enc)
    return out, d


def render(items, transition="none", trans_dur=0.8, look="ដើម",
           fade=True, music=None, output="edited.mp4"):
    clips, durs = [], []
    for i, it in enumerate(items):
        c, d = make_clip(it, i)
        clips.append(c)
        durs.append(d)

    n = len(clips)
    T = 0 if (transition == "none" or n < 2) else min(trans_dur, min(durs) / 2)
    total = sum(durs) - T * (n - 1)

    if T > 0:
        parts, last, acc = [], "[0:v]", durs[0]
        for k in range(1, n):
            lab = f"[x{k}]"
            parts.append(f"{last}[{k}:v]xfade=transition={transition}:"
                         f"duration={T}:offset={acc - T:.3f}{lab}")
            last = lab
            acc += durs[k] - T
        chain = ";".join(parts)
    else:
        ins = "".join(f"[{k}:v]" for k in range(n))
        chain = f"{ins}concat=n={n}:v=1:a=0[x{n-1}]"
        last = f"[x{n-1}]"

    post = []
    if LOOKS.get(look):
        post.append(LOOKS[look])
    if fade:
        post.append("fade=t=in:st=0:d=0.6")
        post.append(f"fade=t=out:st={max(total - 0.6, 0):.2f}:d=0.6")
    chain += f";{last}{','.join(post) if post else 'null'}[v]"

    cmd = ["ffmpeg", "-y"]
    for c in clips:
        cmd += ["-i", c]
    if music:
        cmd += ["-i", music]
    cmd += ["-filter_complex", chain, "-map", "[v]"]
    if music:
        cmd += ["-map", f"{n}:a", "-c:a", "aac", "-af",
                f"afade=t=out:st={max(total - 1.5, 0):.2f}:d=1.5",
                "-t", f"{total:.2f}"]
    cmd += ["-c:v", "libx264", "-preset", "veryfast",
            "-pix_fmt", "yuv420p", output]
    run(cmd)
    return output