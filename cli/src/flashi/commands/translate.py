import json
import os
import re

import click

from flashi.core.config import load_config
from flashi.core.csv_utils import read_csv, read_jsonl, append_jsonl
from flashi.core.llm_client import complete_text
from flashi.core.template_loader import load_prompt_template


def run_translate(force: bool, lang: str | None):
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
        lang_name = lang_entry["name"]
        out_dir = os.path.join(project_dir, "dist", lang_id)
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "dictionary.jsonl")

        existing = read_jsonl(out_path)
        existing_words = {t["word"] for t in existing}

        to_translate = []
        for w in words:
            if force or w["word"] not in existing_words:
                to_translate.append(w)

        if not to_translate:
            click.echo(f"[{lang_id}] All words already translated (use --force to regenerate).")
            continue

        click.echo(f"[{lang_id}] Translating {len(to_translate)} words to {lang_name}...")
        translations = []
        for w in to_translate:
            prompt = load_prompt_template("translate.txt").format(
                target_language=lang_name,
                target_lang_code=lang_id,
                word=w["word"],
                category_code=w["category_code"],
                level_code=w["level_code"],
                pictogram_prompt=w.get("pictogram_prompt", ""),
            )
            result = complete_text(prompt, config.text, response_format={"type": "json_object"})
            try:
                data = json.loads(_extract_json(result))
            except json.JSONDecodeError:
                click.echo(f"  Warning: could not parse translation for '{w['word']}', skipping", err=True)
                continue

            translations.append({
                "word": w["word"],
                "category_code": w["category_code"],
                "level_code": w["level_code"],
                "genre": data.get("genre", ""),
                "translation": data.get("translation", ""),
                "translation_with_article": data.get("translation_with_article", ""),
            })

        append_jsonl(out_path, translations)
        click.echo(f"[{lang_id}] Added {len(translations)} translations to {out_path}")


def _extract_json(text: str) -> str:
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return match.group(0)
    return text
