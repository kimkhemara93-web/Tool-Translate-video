import asyncio
import edge_tts

async def make_voice(text, out_path, voice="km-KH-SreymomNeural"):
    communicate = edge_tts.Communicate(text, voice)
    await communicate.save(out_path)

def text_to_speech(text, out_path="voice.mp3", voice="km-KH-SreymomNeural"):
    asyncio.run(make_voice(text, out_path, voice))
    print("រួចរាល់៖", out_path)

if __name__ == "__main__":
    text_to_speech("សួស្តី ស្វាគមន៍មកកាន់វីដេអូរបស់ខ្ញុំ")