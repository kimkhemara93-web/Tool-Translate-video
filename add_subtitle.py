from translate import translate_lines
import subprocess
from pathlib import Path

def fmt_time(s):
    h = int(s // 3600)
    m = int(s % 3600 // 60)
    sec = int(s % 60)
    return f"{h:02}:{m:02}:{sec:02},000"

def make_srt(lines, seconds_per_line, srt_path="subtitle.srt"):
    with open(srt_path, "w", encoding="utf-8") as f:
        for i, text in enumerate(lines):
            start = i * seconds_per_line
            end = (i + 1) * seconds_per_line
            f.write(f"{i+1}\n{fmt_time(start)} --> {fmt_time(end)}\n{text}\n\n")
    return srt_path

def burn_subtitle(video, srt, output):
    style = "FontName=Khmer UI,FontSize=12,Outline=2,MarginV=40"
    subprocess.run([
        "ffmpeg", "-y", "-i", video,
        "-vf", f"subtitles={srt}:force_style='{style}'",
        "-c:a", "copy", output
    ], check=True)
    print("រួចរាល់៖", output)

# អត្ថបទមួយបន្ទាត់ ក្នុងមួយរូប (ត្រូវស្មើចំនួនរូបភាព)
lines = [
    "Hello, welcome!",
    "This is my first video.",
    "Thank you for watching.",
]

lines=translate_lines(lines)
make_srt(lines, seconds_per_line=3)
burn_subtitle("output.mp4", "subtitle.srt", "output_sub.mp4")