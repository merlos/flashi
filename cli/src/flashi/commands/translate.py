import json
import os
import re
import time
from collections import deque

from flashi.core.config import load_config
from flashi.core.console import error, fatal, format_eta, info, success, warning
from flashi.core.csv_utils import read_csv, read_jsonl, append_jsonl
from flashi.core.llm_client import complete_text
from flashi.core.logger import log
from flashi.core.template_loader import load_prompt_template


def run_translate(force: bool, lang: str | None, batch_size: int | None = None):
    project_dir = os.getcwd()
    config = load_config(project_dir)
    batch_size = batch_size or config.translate.batch_size
    if batch_size < 1:
        fatal("Error: translate.batch_size must be at least 1")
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
        context = f"[{lang_id}] [translation]"
        log(f"{context} Processing language: {lang_name}")

        existing = read_jsonl(out_path)
        existing_senses = {t["sense_id"] for t in existing}
        log(f"{context} Existing translations: {len(existing)}")

        to_translate = []
        for w in words:
            if force or w["sense_id"] not in existing_senses:
                to_translate.append(w)
        log(f"{context} Words to translate: {len(to_translate)}")

        if not to_translate:
            info(f"[{lang_id}] All words already translated (use --force to regenerate).")
            continue

        info(f"[{lang_id}] Translating {len(to_translate)} words to {lang_name}...")
        times = deque(maxlen=50)
        saved = 0
        for start in range(0, len(to_translate), batch_size):
            batch = to_translate[start:start + batch_size]
            end = start + len(batch)
            pending_before = len(to_translate) - start
            info(
                f"  {context} words {start + 1}-{end}/{len(to_translate)} "
                f"(pending={pending_before})"
            )
            prompt_words = [
                {
                    "sense_id": w["sense_id"],
                    "word": w["word"],
                    "part_of_speech": w["part_of_speech"],
                    "definition": w["definition"],
                    "category_code": w["category_code"],
                    "level_code": w["level_code"],
                    "image_prompt": w["image_prompt"],
                }
                for w in batch
            ]
            prompt = load_prompt_template("translate.txt").format(
                target_language=lang_name,
                target_lang_code=lang_id,
                words_json=json.dumps(prompt_words, ensure_ascii=False, indent=2),
            )
            t0 = time.monotonic()
            result = complete_text(prompt, config.text, log_context=context)
            elapsed = time.monotonic() - t0
            times.append(elapsed / len(batch))
            avg = sum(times) / len(times)
            pending = len(to_translate) - end
            remaining = avg * pending
            info(
                f"  {context} completed={end}/{len(to_translate)} pending={pending} "
                f"time={elapsed:.1f}s avg={avg:.1f}s/word "
                f"remaining={format_eta(remaining)}"
            )
            try:
                response_entries = json.loads(_extract_json(result))
                if not isinstance(response_entries, list):
                    raise ValueError("response is not a JSON array")
            except (json.JSONDecodeError, ValueError):
                log(f"{context} Prompt sent:\n{prompt}")
                if result:
                    log(f"{context} Raw response:\n{result}")
                warning(
                    f"[{lang_id}] Warning: could not parse translations for words "
                    f"{start + 1}-{end}, skipping batch"
                )
                continue

            by_sense = {
                item.get("sense_id"): item
                for item in response_entries
                if isinstance(item, dict) and item.get("sense_id")
            }
            entries = []
            for w in batch:
                data = by_sense.get(w["sense_id"])
                if not data:
                    warning(
                        f"[{lang_id}] Warning: no translation returned for "
                        f"'{w['word']}' ({w['sense_id']}), skipping"
                    )
                    continue
                is_noun = w["part_of_speech"] == "noun"
                entries.append({
                    "sense_id": w["sense_id"],
                    "word": w["word"],
                    "part_of_speech": w["part_of_speech"],
                    "definition": w["definition"],
                    "category_code": w["category_code"],
                    "level_code": w["level_code"],
                    "grammatical_gender": data.get("grammatical_gender") if is_noun else None,
                    "translation": data.get("translation", ""),
                    "translation_with_article": data.get("translation_with_article") if is_noun else None,
                })
            append_jsonl(out_path, entries)
            saved += len(entries)

        if saved:
            success(f"[{lang_id}] Saved {saved} translations to {out_path}")


def _extract_json(text: str) -> str:
    match = re.search(r"(?:\[.*\]|\{.*\})", text, re.DOTALL)
    if match:
        return match.group(0)
    return text
