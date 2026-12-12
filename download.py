import subprocess
import sys

def download(url, output="input.mp4"):
    subprocess.run([
        sys.executable, "-m", "yt_dlp",
        "-f", "bv*[height<=720]+ba/b[height<=720]",
        "--merge-output-format", "mp4",
        "-o", output,
        "--force-overwrites",
        url,
    ], check=True)
    return output

if __name__ == "__main__":
    url = input("Past link video៖ ")
    download(url.strip())
    print("រួចរាល់៖ input.mp4")