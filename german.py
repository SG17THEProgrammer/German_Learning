import asyncio
import os
import re
from deep_translator import MyMemoryTranslator
import edge_tts

# Settings
PARENT_FOLDER = "audio_transcript"
VOICE = "de-DE-KatjaNeural"  # Options: de-DE-KatjaNeural, de-DE-ConradNeural
SPEED = "-10%"              

def make_safe_folder_name(text: str) -> str:
    # Remove punctuation/invalid filename characters and replace spaces with underscores
    clean_name = re.sub(r'[^\w\s-]', '', text.lower()).strip()
    clean_name = re.sub(r'[-\s]+', '_', clean_name)
    # Limit folder name length to 40 chars in case you enter a long sentence
    return clean_name[:40] or "phrase"

def translate_to_german(english_text: str) -> str:
    translator = MyMemoryTranslator(source="en-GB", target="de-DE")
    return translator.translate(english_text)

async def text_to_german_speech(german_text: str, output_path: str):
    communicate = edge_tts.Communicate(text=german_text, voice=VOICE, rate=SPEED)
    await communicate.save(output_path)

async def main():
    english_text = input("Enter English text to learn in German: ").strip()
    if not english_text:
        print("No text entered.")
        return

    # 1. Translate English -> German
    german_text = translate_to_german(english_text)
    print(f"\nEnglish: {english_text}")
    print(f"German:  {german_text}")

    # 2. Create parent and phrase subfolders: audio_transcript/<phrase_name>/
    phrase_folder_name = make_safe_folder_name(english_text)
    target_folder = os.path.join(PARENT_FOLDER, phrase_folder_name)
    os.makedirs(target_folder, exist_ok=True)

    # 3. Define file paths inside the subfolder
    audio_path = os.path.join(target_folder, "audio.mp3")
    text_path = os.path.join(target_folder, "text_translation.txt")

    # 4. Save the text translation file (UTF-8 preserves German umlauts like ä, ö, ü, ß)
    with open(text_path, "w", encoding="utf-8") as f:
        f.write(f"English: {english_text}\n")
        f.write(f"German:  {german_text}\n")

    # 5. Generate and save the German audio file
    await text_to_german_speech(german_text, audio_path)

    print(f"\nSaved successfully inside: {target_folder}/")
    print(f" - {audio_path}")
    print(f" - {text_path}")

if __name__ == "__main__":
    asyncio.run(main())
