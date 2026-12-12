# import subprocess
# import time
# import wave
# from pathlib import Path

# import numpy as np
# from faster_whisper import WhisperModel

# from pipeline import (translate_lines, make_voice, audio_duration,
#                       srt_time, burn_subtitle, run, LANG_MAP)

# SR = 16000


# def extract_audio(video, wav="audio.wav"):
#     run(["ffmpeg", "-y", "-i", video, "-vn", "-ac", "1", "-ar", str(SR), wav])
#     return wav


# def transcribe(wav):
#     with wave.open(wav, "rb") as w:
#         frames = w.readframes(w.getnframes())
#     audio = np.frombuffer(frames, dtype=np.int16).astype(np.float32) / 32768.0
#     model = WhisperModel("small", compute_type="int8")
#     segs, info = model.transcribe(audio)
#     return [(s.start, s.end, s.text.strip()) for s in segs], info.language


# def fit_speed(mp3, slot, out_wav):
#     """ប្តូរល្បឿនសំឡេងឲ្យចុះក្នុង slot (ល្បឿនអតិបរមា 1.6x)"""
#     dur = audio_duration(mp3)
#     speed = min(max(dur / slot, 1.0), 1.6) if slot > 0 else 1.0
#     run(["ffmpeg", "-y", "-i", mp3, "-filter:a", f"atempo={speed:.3f}",
#          "-ac", "1", "-ar", str(SR), out_wav])
#     return out_wav


# def read_wav(path):
#     with wave.open(path, "rb") as w:
#         data = w.readframes(w.getnframes())
#     return np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0


# def dub(video="input.mp4", output="dubbed.mp4", voice=None):
#     if voice:
#         import pipeline
#         pipeline.VOICE = voice
#     print("1/5 ទាញសំឡេង...")
#     wav = extract_audio(video)
#     print("2/5 Whisper...")
#     segs, lang = transcribe(wav)
#     print("ភាសាដើម:", lang, "| segments:", len(segs))

#     print("3/5 បកប្រែ...")
#     src = "en-US" if lang == "en" else lang
#     texts = translate_lines([t for _, _, t in segs], "km-KH") if lang == "en" else [t for _, _, t in segs]
#     print(texts)

#     print("4/5 សំឡេងខ្មែរ...")
#     total = int((segs[-1][1] + 1) * SR)
#     track = np.zeros(total, dtype=np.float32)
#     for i, ((start, end, _), text) in enumerate(zip(segs, texts)):
#         mp3 = f"seg_{i}.mp3"
#         make_voice(text, mp3)
#         w = fit_speed(mp3, end - start, f"seg_{i}.wav")
#         a = read_wav(w)
#         s = int(start * SR)
#         e = min(s + len(a), total)
#         track[s:e] += a[: e - s]
#         time.sleep(1)

#     pcm = (np.clip(track, -1, 1) * 32767).astype(np.int16)
#     with wave.open("dub.wav", "wb") as w:
#         w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
#         w.writeframes(pcm.tobytes())

#     # subtitle ខ្មែរតាមពេលវេលាពិត
#     with open("dub.srt", "w", encoding="utf-8") as f:
#         for i, ((s, e, _), t) in enumerate(zip(segs, texts)):
#             f.write(f"{i+1}\n{srt_time(s)} --> {srt_time(e)}\n{t}\n\n")

#     print("5/5 ជំនួសសំឡេង + subtitle...")
#     burn_subtitle(video, "dub.srt", "dub_sub.mp4")
#     run(["ffmpeg", "-y", "-i", "dub_sub.mp4", "-i", "dub.wav",
#          "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
#          "-shortest", output])
#     print("រួចរាល់៖", output)


# if __name__ == "__main__":
#     dub()




#     # 
# # import hashlib
# # import time
# # import wave
# # from pathlib import Path

# # import numpy as np
# # from faster_whisper import WhisperModel

# # import pipeline
# # from pipeline import (translate_lines, make_voice, audio_duration,
# #                       srt_time, burn_subtitle, run)

# # SR = 16000
# # CACHE = Path("dub_cache")


# # def extract_audio(video, wav="audio.wav"):
# #     run(["ffmpeg", "-y", "-i", video, "-vn", "-ac", "1",
# #          "-ar", str(SR), wav])
# #     return wav


# # def read_wav(path):
# #     with wave.open(path, "rb") as w:
# #         data = w.readframes(w.getnframes())
# #     return np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0


# # def write_wav(path, samples):
# #     pcm = (np.clip(samples, -1, 1) * 32767).astype(np.int16)
# #     with wave.open(path, "wb") as w:
# #         w.setnchannels(1)
# #         w.setsampwidth(2)
# #         w.setframerate(SR)
# #         w.writeframes(pcm.tobytes())


# # def transcribe(wav):
# #     audio = read_wav(wav)
# #     model = WhisperModel("small", compute_type="int8")
# #     segs, info = model.transcribe(audio)
# #     items = [(s.start, s.end, s.text.strip()) for s in segs if s.text.strip()]
# #     return items, info.language


# # def fit_speed(mp3, slot, out_wav):
# #     """បង្កើនល្បឿនសំឡេងឲ្យចុះក្នុង slot (អតិបរមា 1.6x)"""
# #     dur = audio_duration(mp3)
# #     speed = min(max(dur / slot, 1.0), 1.6) if slot > 0 else 1.0
# #     run(["ffmpeg", "-y", "-i", mp3, "-filter:a", f"atempo={speed:.3f}",
# #          "-ac", "1", "-ar", str(SR), out_wav])
# #     return out_wav


# # def voice_for(text, voice):
# #     """បង្កើតសំឡេង (មាន cache តាម text+voice)"""
# #     CACHE.mkdir(exist_ok=True)
# #     key = hashlib.md5(f"{voice}|{text}".encode("utf-8")).hexdigest()
# #     mp3 = CACHE / f"{key}.mp3"
# #     if not mp3.exists():
# #         make_voice(text, str(mp3), voice)
# #         time.sleep(1.5)
# #     return str(mp3)


# # def dub(video="input.mp4", output="dubbed.mp4", voice=None):
# #     voice = voice or pipeline.VOICE
# #     pipeline.VOICE = voice

# #     print("1/5 ទាញសំឡេង...")
# #     wav = extract_audio(video)

# #     print("2/5 Whisper...")
# #     segs, lang = transcribe(wav)
# #     if not segs:
# #         raise RuntimeError("រកមិនឃើញការនិយាយក្នុង video")
# #     print("ភាសាដើម:", lang, "| segments:", len(segs))

# #     print("3/5 បកប្រែ...")
# #     originals = [t for _, _, t in segs]
# #     texts = translate_lines(originals, "km-KH") if lang != "km" else originals
# #     for o, t in zip(originals, texts):
# #         print(f"  {o}  ->  {t}")

# #     print("4/5 សំឡេងខ្មែរ...")
# #     total = int((segs[-1][1] + 5) * SR)
# #     track = np.zeros(total, dtype=np.float32)
# #     cursor = 0  # ចុងនៃសំឡេងមុន ដើម្បីកុំឲ្យជាន់គ្នា
# #     for i, ((start, end, _), text) in enumerate(zip(segs, texts)):
# #         print(f"  segment {i + 1}/{len(segs)}")
# #         mp3 = voice_for(text, voice)
# #         wav_i = fit_speed(mp3, end - start, str(CACHE / f"seg_{i}.wav"))
# #         a = read_wav(wav_i)
# #         s = max(int(start * SR), cursor)
# #         e = s + len(a)
# #         if e > len(track):
# #             track = np.pad(track, (0, e - len(track)))
# #         track[s:e] += a
# #         cursor = e

# #     write_wav("dub.wav", track)

# #     with open("dub.srt", "w", encoding="utf-8") as f:
# #         for i, ((s, e, _), t) in enumerate(zip(segs, texts)):
# #             f.write(f"{i + 1}\n{srt_time(s)} --> {srt_time(e)}\n{t}\n\n")

# #     print("5/5 ជំនួសសំឡេង + subtitle...")
# #     burn_subtitle(video, "dub.srt", "dub_sub.mp4")
# #     run(["ffmpeg", "-y", "-i", "dub_sub.mp4", "-i", "dub.wav",
# #          "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
# #          "-shortest", output])
# #     print("រួចរាល់៖", output)
# #     return output


# # if __name__ == "__main__":
# #     dub()










import hashlib
import subprocess
import time
import wave
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel

import pipeline
from pipeline import (translate_lines, make_voice, audio_duration,
                      srt_time, burn_subtitle, run, LANG_MAP)

SR = 16000
CACHE = Path("dub_cache")
# KEEP_BACKGROUND = True  # លាយសំឡេងដើមតិចៗ (ប្តូរជា False ដើម្បីជំនួសទាំងស្រុង)
KEEP_BACKGROUND = False


def extract_audio(video, wav="audio.wav"):
    run(["ffmpeg", "-y", "-i", video, "-vn", "-ac", "1",
         "-ar", str(SR), wav])
    return wav


def read_wav(path):
    with wave.open(path, "rb") as w:
        data = w.readframes(w.getnframes())
    return np.frombuffer(data, dtype=np.int16).astype(np.float32) / 32768.0


def write_wav(path, samples):
    pcm = (np.clip(samples, -1, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(pcm.tobytes())


def has_audio(video):
    r = subprocess.run(
        ["ffprobe", "-v", "error", "-select_streams", "a",
         "-show_entries", "stream=index", "-of", "csv=p=0", video],
        capture_output=True, text=True)
    return bool(r.stdout.strip())


def transcribe(wav):
    audio = read_wav(wav)
    model = WhisperModel("small", compute_type="int8")
    segs, info = model.transcribe(audio)
    items = [(s.start, s.end, s.text.strip()) for s in segs if s.text.strip()]
    return items, info.language


def fit_speed(mp3, slot, out_wav):
    """បង្កើនល្បឿនសំឡេងឲ្យចុះក្នុង slot (អតិបរមា 1.6x)"""
    dur = audio_duration(mp3)
    speed = min(max(dur / slot, 1.0), 1.6) if slot > 0 else 1.0
    run(["ffmpeg", "-y", "-i", mp3, "-filter:a", f"atempo={speed:.3f}",
         "-ac", "1", "-ar", str(SR), out_wav])
    return out_wav


def voice_for(text, voice):
    """បង្កើតសំឡេង មាន cache តាម text+voice"""
    CACHE.mkdir(exist_ok=True)
    key = hashlib.md5(f"{voice}|{text}".encode("utf-8")).hexdigest()
    mp3 = CACHE / f"{key}.mp3"
    if not mp3.exists():
        make_voice(text, str(mp3), voice)
        time.sleep(1.5)
    return str(mp3)


def dub(video="input.mp4", output="dubbed.mp4", voice=None):
    voice = voice or pipeline.VOICE
    pipeline.VOICE = voice

    print("1/5 ទាញសំឡេង...")
    wav = extract_audio(video)

    print("2/5 Whisper...")
    segs, lang = transcribe(wav)
    if not segs:
        raise RuntimeError("រកមិនឃើញការនិយាយក្នុង video")
    print("ភាសាដើម:", lang, "| segments:", len(segs))

    print("3/5 បកប្រែ...")
    originals = [t for _, _, t in segs]
    src = LANG_MAP.get(lang)
    if lang == "km":
        texts = originals
    elif src is None:
        raise RuntimeError(f"ភាសា '{lang}' មិនទាន់គាំទ្រ សូមបន្ថែមក្នុង LANG_MAP")
    else:
        texts = translate_lines(originals, "km-KH", src)
    for o, t in zip(originals, texts):
        print(f"  {o}  ->  {t}")

    print("4/5 សំឡេងខ្មែរ...")
    total = int((segs[-1][1] + 5) * SR)
    track = np.zeros(total, dtype=np.float32)
    cursor = 0
    for i, ((start, end, _), text) in enumerate(zip(segs, texts)):
        print(f"  segment {i + 1}/{len(segs)}")
        mp3 = voice_for(text, voice)
        wav_i = fit_speed(mp3, end - start, str(CACHE / f"seg_{i}.wav"))
        a = read_wav(wav_i)
        s = max(int(start * SR), cursor)
        e = s + len(a)
        if e > len(track):
            track = np.pad(track, (0, e - len(track)))
        track[s:e] += a
        cursor = e
    write_wav("dub.wav", track)

    with open("dub.srt", "w", encoding="utf-8") as f:
        for i, ((s, e, _), t) in enumerate(zip(segs, texts)):
            f.write(f"{i + 1}\n{srt_time(s)} --> {srt_time(e)}\n{t}\n\n")

    # print("5/5 ជំនួសសំឡេង + subtitle...")
    # burn_subtitle(video, "dub.srt", "dub_sub.mp4")
    # if KEEP_BACKGROUND and has_audio("dub_sub.mp4"):run(["ffmpeg", "-y", "-i", "dub_sub.mp4", "-i", "dub.wav",
    #          "-filter_complex",
    #          "[0:a]volume=0.15[bg];[1:a]volume=1.5[fg];"
    #          "[bg][fg]amix=inputs=2:duration=longest:normalize=0[a]",
    #          "-map", "0:v", "-map", "[a]",
    #          "-c:v", "copy", "-c:a", "aac", output])
    # else:
    #     run(["ffmpeg", "-y", "-i", "dub_sub.mp4", "-i", "dub.wav",
    #          "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac",
    #          "-shortest", output])
    # print("រួចរាល់៖", output)
    # return output


    print("5/5 បញ្ចូលគ្នាជា video តែមួយ...")
    tmp = "dub_tmp.mp4"
    burn_subtitle(video, "dub.srt", tmp)
    # ជំនួសសំឡេងដើមទាំងស្រុង ដោយសំឡេងខ្មែរ
    run(["ffmpeg", "-y", "-i", tmp, "-i", "dub.wav",
         "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-shortest", output])

    # លុបឯកសារបណ្តោះអាសន្ន
    for f in [tmp, "dub.wav", "dub.srt", "audio.wav"]:
        Path(f).unlink(missing_ok=True)
    print("រួចរាល់៖", output)
    return output


if __name__ == "__main__":
    dub()