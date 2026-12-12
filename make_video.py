# import subprocess
# from pathlib import Path

# def images_to_video(image_dir, output, seconds_per_image=3):
#     images = sorted(Path(image_dir).glob("*.jpg"))
#     if not images:
#         print("រកមិនឃើញរូបភាពទេ")
#         return

#     # បង្កើតបញ្ជីរូបភាពសម្រាប់ FFmpeg
#     with open("list.txt", "w", encoding="utf-8") as f:
#         for img in images:
#             f.write(f"file '{img.as_posix()}'\n")
#             f.write(f"duration {seconds_per_image}\n")
#         # FFmpeg ត្រូវការរូបចុងក្រោយម្តងទៀត
#         f.write(f"file '{images[-1].as_posix()}'\n")

#     cmd = [
#         "ffmpeg", "-y",
#         "-f", "concat", "-safe", "0", "-i", "list.txt",
#         "-vf", "scale=1280:720:force_original_aspect_ratio=decrease,"
#                "pad=1280:720:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
#         "-r", "30",
#         output,
#     ]
#     subprocess.run(cmd, check=True)
#     print("រួចរាល់៖", output)

# images_to_video(".", "output.mp4", 3)



# step 2
import subprocess
from pathlib import Path

def images_to_video(image_dir, output, seconds_per_image=3):
    exts = {".jpg", ".jpeg", ".png", ".webp"}
    images = sorted(
        p for p in Path(image_dir).iterdir()
        if p.suffix.lower() in exts
    )
    if not images:
        print("រកមិនឃើញរូបភាពទេ")
        return

    fps = 30
    frames = seconds_per_image * fps
    clips = []

    # ១. បង្កើត clip zoom សម្រាប់រូបនីមួយៗ
    for i, img in enumerate(images):
        clip = f"clip_{i}.mp4"
        zoom = (
            f"scale=2560:1440:force_original_aspect_ratio=increase,"
            f"crop=2560:1440,"
            f"zoompan=z='min(zoom+0.0015,1.3)':d={frames}"
            f":x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)'"
            f":s=1280x720:fps={fps},format=yuv420p"
        )
        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-i", str(img),
            "-vf", zoom, "-t", str(seconds_per_image), clip
        ], check=True)
        clips.append(clip)

    # ២. ភ្ជាប់ clip ទាំងអស់
    with open("list.txt", "w", encoding="utf-8") as f:
        for c in clips:
            f.write(f"file '{c}'\n")

    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0",
        "-i", "list.txt", "-c", "copy", output
    ], check=True)

    print("រួចរាល់៖", output)

images_to_video(".", "output.mp4", 3)