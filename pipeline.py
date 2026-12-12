import asyncio
import time
import subprocess
from pathlib import Path

import edge_tts
from deep_translator import MyMemoryTranslator

FPS = 30
VOICE = "km-KH-SreymomNeural"
FONT = "Khmer UI"


def run(cmd):
    subprocess.run(cmd, check=True)


LANG_MAP = {
    "en": "en-US", "th": "th-TH", "ja": "ja-JP", "zh": "zh-CN",
    "ko": "ko-KR", "fr": "fr-FR", "es": "es-ES", "de": "de-DE",
    "vi": "vi-VN", "id": "id-ID", "ru": "ru-RU", "hi": "hi-IN",
}


def translate_lines(lines, target="km-KH", source="en-US"):
    tr = MyMemoryTranslator(source=source, target=target)
    out = []
    for line in lines:
        try:
            out.append(tr.translate(line))
        except Exception as e:
            print("បកប្រែមិនបាន:", e)
            out.append(line)
        time.sleep(0.5)
    return out


def make_voice(text, path="voice.mp3", voice=VOICE):
    async def _go():
        await edge_tts.Communicate(text, voice).save(path)
    last = None
    for attempt in range(4):
        try:
            asyncio.run(_go())
            return path
        except Exception as e:
            last = e
            print(f"សំឡេងបរាជ័យ (ដងទី {attempt+1}), ព្យាយាមម្តងទៀត...")
            time.sleep(5 * (attempt + 1))
    raise last


def audio_duration(path):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", path],
        capture_output=True, text=True, check=True)
    return float(r.stdout.strip())


def images_to_video(image_dir, per_image, output="video.mp4"):
    exts = {".jpg", ".jpeg", ".png", ".webp"}
    images = sorted(p for p in Path(image_dir).iterdir()
                    if p.suffix.lower() in exts)
    if not images:
        raise SystemExit("រកមិនឃើញរូបភាពទេ")
    frames = int(per_image * FPS)
    clips = []
    for i, img in enumerate(images):
        clip = f"clip_{i}.mp4"
        vf = (
            "scale=2560:1440:force_original_aspect_ratio=increase,"
            "crop=2560:1440,"
            f"zoompan=z='min(zoom+0.0015,1.3)':d={frames}"
            ":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
            f":s=1280x720:fps={FPS},format=yuv420p"
        )
        run(["ffmpeg", "-y", "-loop", "1", "-i", str(img),
             "-vf", vf, "-t", str(per_image), clip])
        clips.append(clip)
    with open("list.txt", "w", encoding="utf-8") as f:
        for c in clips:
            f.write(f"file '{c}'\n")
    run(["ffmpeg", "-y", "-f", "concat", "-safe", "0",
         "-i", "list.txt", "-c", "copy", output])
    return output


def srt_time(s):
    ms = int(round(s * 1000))
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    sec, ms = divmod(ms, 1000)
    return f"{h:02}:{m:02}:{sec:02},{ms:03}"


def make_srt(lines, total, path="subtitle.srt"):
    per = total / len(lines)
    with open(path, "w", encoding="utf-8") as f:
        for i, text in enumerate(lines):
            f.write(f"{i+1}\n{srt_time(i*per)} --> {srt_time((i+1)*per)}\n{text}\n\n")
    return path


def burn_subtitle(video, srt, output):
    style = f"FontName={FONT},FontSize=24,Outline=2,MarginV=40"
    run(["ffmpeg", "-y", "-i", video,
         "-vf", f"subtitles={srt}:force_style='{style}'",
         "-c:a", "copy", output])


def add_audio(video, audio, output):
    run(["ffmpeg", "-y", "-i", video, "-i", audio,
         "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-shortest", output])


def build(lines, image_dir="images", target="km-KH", output="final.mp4"):
    print("1/5 បកប្រែ...")
    translated = translate_lines(lines, target)
    print("2/5 បង្កើតសំឡេង...")
    make_voice(" ".join(translated))
    total = audio_duration("voice.mp3") + 0.5
    n_images = len([p for p in Path(image_dir).iterdir()
                    if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}])
    print("3/5 បង្កើត video...")
    images_to_video(image_dir, total / n_images)
    print("4/5 បន្ថែម subtitle...")
    make_srt(translated, total)
    burn_subtitle("video.mp4", "subtitle.srt", "video_sub.mp4")
    print("5/5 ភ្ជាប់សំឡេង...")
    add_audio("video_sub.mp4", "voice.mp3", output)
    print("រួចរាល់៖", output)
    return output


if __name__ == "__main__":
    build([
        "Hello, welcome!",
        "This is my first video.",
        "Thank you for watching.",
    ])