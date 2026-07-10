import os

from flashi.core.config import load_config
from flashi.core.console import error, fatal, info, success
from flashi.core.csv_utils import read_csv, read_jsonl
from flashi.core.llm_client import generate_speech
from flashi.core.logger import log


def run_speak(force: bool, lang: str | None):
    project_dir = os.getcwd()
    config = load_config(project_dir)
    words = read_csv(os.path.join(project_dir, "words.csv"))
    langs = read_csv(os.path.join(project_dir, "dist", "langs.csv"))
    log(f"Loaded {len(words)} words, {len(langs)} languages")

    if lang:
        langs = [l for l in langs if l["id"] == lang]
        if not langs:
            fatal(f"Error: language '{lang}' not found in dist/langs.csv")
        log(f"Filtered to single language: {lang}")

    for lang_entry in langs:
        lang_id = lang_entry["id"]
        translations_path = os.path.join(project_dir, "dist", lang_id, "dictionary.jsonl")
        if not os.path.exists(translations_path):
            error(f"[{lang_id}] No dictionary.jsonl found. Run 'flashi translate' first.")
            continue
        log(f"Processing language: {lang_id}")

        translations = read_jsonl(translations_path)
        trans_by_word = {t["word"]: t for t in translations}
        log(f"  Loaded {len(translations)} translations")

        audio_dir = os.path.join(project_dir, "dist", lang_id, "audio")
        os.makedirs(audio_dir, exist_ok=True)
        log(f"  Audio directory: {audio_dir}")

        to_speak = []
        for w in words:
            if w["word"] not in trans_by_word:
                continue
            audio_path = os.path.join(audio_dir, f"{w['word']}.mp3")
            exists = os.path.exists(audio_path)
            log(f"  '{w['word']}.mp3' exists={exists}")
            if force or not exists:
                to_speak.append((w, trans_by_word[w["word"]]))

        log(f"  Audio files to generate: {len(to_speak)}")
        if not to_speak:
            info(f"[{lang_id}] All audio files exist (use --force to regenerate).")
            continue

        info(f"[{lang_id}] Generating {len(to_speak)} audio files...")
        for w, t in to_speak:
            text = t.get("translation_with_article") or t.get("translation", "")
            log(f"  Speaking '{w['word']}' -> '{text}'")
            info(f"  [{lang_id}] Speaking '{w['word']}' -> '{text}'")
            audio_data = generate_speech(text, config.audio, lang=lang_id)
            audio_path = os.path.join(audio_dir, f"{w['word']}.mp3")
            with open(audio_path, "wb") as f:
                f.write(audio_data)
            log(f"  Saved {len(audio_data)} bytes")

        success(f"[{lang_id}] Generated {len(to_speak)} audio files in {audio_dir}")
