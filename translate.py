import time
from deep_translator import MyMemoryTranslator

def translate_lines(lines, target_lang="km-KH"):
    translator = MyMemoryTranslator(source="en-US", target=target_lang)
    result = []
    for line in lines:
        try:
            result.append(translator.translate(line))
        except Exception as e:
            print("បកប្រែមិនបាន:", e)
            result.append(line)
        time.sleep(1)
    return result

if __name__ == "__main__":
    test = ["Hello, welcome!", "This is my first video."]
    print(translate_lines(test))