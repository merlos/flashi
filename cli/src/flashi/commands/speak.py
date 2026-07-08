import os

import click

from flashi.core.config import load_config
from flashi.core.csv_utils import read_csv, read_jsonl
from flashi.core.llm_client import generate_speech


def run_speak(force: bool, lang: str | None):
    project_dir = os.getcwd()
    config = load_config(project_dir)
    words = read_csv(os.path.join(project_dir, "words.csv"))
    langs = read_csv(os.path.join(project_dir, "dist", "langs.csv"))

    if lang:
        langs = [l for l in langs if l["id"] == lang]
        if not langs:
            click.echo(f"Error: language '{lang}' not found in dist/langs.csv", err=True)
            raise click.Abort()

    for lang_entry in langs:
        lang_id = lang_entry["id"]
        translations_path = os.path.join(project_dir, "dist", lang_id, "dictionary.jsonl")
        if not os.path.exists(translations_path):
            click.echo(f"[{lang_id}] No dictionary.jsonl found. Run 'flashi translate' first.", err=True)
            continue

        translations = read_jsonl(translations_path)
        trans_by_word = {t["word"]: t for t in translations}

        audio_dir = os.path.join(project_dir, "dist", lang_id, "audio")
        os.makedirs(audio_dir, exist_ok=True)

        to_speak = []
        for w in words:
            if w["word"] not in trans_by_word:
                continue
            audio_path = os.path.join(audio_dir, f"{w['word']}.mp3")
            if force or not os.path.exists(audio_path):
                to_speak.append((w, trans_by_word[w["word"]]))

        if not to_speak:
            click.echo(f"[{lang_id}] All audio files exist (use --force to regenerate).")
            continue

        click.echo(f"[{lang_id}] Generating {len(to_speak)} audio files...")
        for w, t in to_speak:
            text = t.get("translation_with_article") or t.get("translation", "")
            click.echo(f"  Speaking '{w['word']}' -> '{text}'")
            audio_data = generate_speech(text, config.audio)
            audio_path = os.path.join(audio_dir, f"{w['word']}.mp3")
            with open(audio_path, "wb") as f:
                f.write(audio_data)

        click.echo(f"[{lang_id}] Generated {len(to_speak)} audio files in {audio_dir}")
