import json
import os
import re
import time
from collections import deque

from flashi.core.config import load_config
from flashi.core.console import error, fatal, info, success, warning
from flashi.core.csv_utils import read_csv, read_jsonl, append_jsonl
from flashi.core.llm_client import complete_text
from flashi.core.logger import log
from flashi.core.template_loader import load_prompt_template


def _format_eta(seconds: float) -> str:
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    if hours:
        return f"{hours}h {minutes:02d}m"
    return f"{minutes}m"


def run_translate(force: bool, lang: str | None):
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
        lang_name = lang_entry["name"]
        out_dir = os.path.join(project_dir, "dist", lang_id)
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "dictionary.jsonl")
        log(f"Processing language: {lang_id} ({lang_name})")

        existing = read_jsonl(out_path)
        existing_words = {t["word"] for t in existing}
        log(f"  Existing translations: {len(existing)}")

        to_translate = []
        for w in words:
            if force or w["word"] not in existing_words:
                to_translate.append(w)
        log(f"  Words to translate: {len(to_translate)}")

        if not to_translate:
            info(f"[{lang_id}] All words already translated (use --force to regenerate).")
            continue

        info(f"[{lang_id}] Translating {len(to_translate)} words to {lang_name}...")
        times = deque(maxlen=50)
        total_start = time.monotonic()
        translations = []
        for i, w in enumerate(to_translate):
            log(f"  Translating '{w['word']}' ({i+1}/{len(to_translate)})")
            prompt = load_prompt_template("translate.txt").format(
                target_language=lang_name,
                target_lang_code=lang_id,
                word=w["word"],
                category_code=w["category_code"],
                level_code=w["level_code"],
                pictogram_prompt=w.get("pictogram_prompt", ""),
            )
            t0 = time.monotonic()
            result = complete_text(prompt, config.text)
            elapsed = time.monotonic() - t0
            try:
                data = json.loads(_extract_json(result))
            except json.JSONDecodeError:
                log(f"Prompt sent:\n{prompt}")
                if result:
                    log(f"Raw response:\n{result}")
                warning(f"Warning: could not parse translation for '{w['word']}', skipping")
                continue

            times.append(elapsed)
            if times:
                avg = sum(times) / len(times)
                remaining = avg * (len(to_translate) - i - 1)
                log(f"  avg={avg:.1f}s/word  remaining={_format_eta(remaining)}")

            translations.append({
                "word": w["word"],
                "category_code": w["category_code"],
                "level_code": w["level_code"],
                "genre": data.get("genre", ""),
                "translation": data.get("translation", ""),
                "translation_with_article": data.get("translation_with_article", ""),
            })

        append_jsonl(out_path, translations)
        success(f"[{lang_id}] Added {len(translations)} translations to {out_path}")


def _extract_json(text: str) -> str:
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return match.group(0)
    return text
