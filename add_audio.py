import subprocess

def add_audio(video, audio, output):
    subprocess.run([
        "ffmpeg", "-y",
        "-i", video,
        "-i", audio,
        "-map", "0:v", "-map", "1:a",
        "-c:v", "copy", "-c:a", "aac",
        "-shortest",
        output
    ], check=True)
    print("រួចរាល់៖", output)

if __name__ == "__main__":
    add_audio("output_sub.mp4", "voice.mp3", "final.mp4")