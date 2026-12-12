import wave
import numpy as np
from faster_whisper import WhisperModel

# អានឯកសារ WAV (16kHz, mono) ដោយខ្លួនឯង
with wave.open("audio.wav", "rb") as w:
    frames = w.readframes(w.getnframes())
audio = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0

model = WhisperModel("small", compute_type="int8")
segments, info = model.transcribe(audio)
print("ភាសាដែលទាយបាន:", info.language)
for s in segments:
    print(f"{s.start:.1f}-{s.end:.1f}: {s.text}")