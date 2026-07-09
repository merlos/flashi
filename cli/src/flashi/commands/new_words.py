import os
import re

from flashi.core.config import load_config
from flashi.core.console import error, fatal, info, success
from flashi.core.csv_utils import read_csv, append_csv, deduplicate_words
from flashi.core.llm_client import complete_text
from flashi.core.logger import log
from flashi.core.models import Config
from flashi.core.template_loader import load_prompt_template


def run_new_words(count: int):
    project_dir = os.getcwd()
    config = load_config(project_dir)
    words_path = os.path.join(project_dir, "words.csv")
    categories_path = os.path.join(project_dir, "dist", "categories.csv")
    levels_path = os.path.join(project_dir, "dist", "levels.csv")

    existing_words = read_csv(words_path)
    log(f"Loaded {len(existing_words)} existing words")

    categories = [r["code"] for r in read_csv(categories_path)]
    levels = [r["code"] for r in read_csv(levels_path)]
    log(f"Categories: {categories}")
    log(f"Levels: {levels}")

    existing_slugs = ", ".join(w["word"] for w in existing_words) if existing_words else "none"
    existing_slugs = existing_slugs[:2000]  # avoid huge prompts

    prompt = load_prompt_template("new_words.txt").format(
        categories=", ".join(categories),
        levels=", ".join(levels),
        existing_words=existing_slugs or "none",
        count=count,
    )
    log(f"Prompt template loaded, requesting {count} words")

    info(f"Generating {count} new words...")
    result = complete_text(prompt, config.text)
    log(f"LLM response length: {len(result)} chars")

    parsed = _parse_csv_from_text(result)
    log(f"Parsed {len(parsed)} rows from LLM response")
    if not parsed:
        fatal("Error: LLM returned no parseable words")

    # Validate each row has required fields
    valid = []
    for row in parsed:
        w = row.get("word", "").strip().lower()
        cat = row.get("category_code", "").strip()
        lvl = row.get("level_code", "").strip()
        pict = row.get("pictogram_prompt", "").strip()
        if w and cat and lvl and pict:
            valid.append({
                "word": w,
                "category_code": cat,
                "level_code": lvl,
                "pictogram_prompt": pict,
            })

    # Deduplicate against existing + generated
    all_data = existing_words + valid
    deduped = deduplicate_words(all_data)
    new_unique = deduped[len(existing_words):]

    if not new_unique:
        info("No new unique words generated (all were duplicates).")
        return

    append_csv(words_path, new_unique)
    success(f"Added {len(new_unique)} new words to words.csv")

    duplicates_skipped = len(valid) - len(new_unique)
    if duplicates_skipped:
        info(f"  ({duplicates_skipped} duplicates skipped)")


def _parse_csv_from_text(text: str) -> list[dict]:
    lines = text.strip().splitlines()
    header_idx = None
    for i, line in enumerate(lines):
        if line.strip().startswith("word"):
            header_idx = i
            break
    if header_idx is None:
        return []

    headers = [h.strip().lower() for h in lines[header_idx].split(",")]
    rows = []
    for line in lines[header_idx + 1:]:
        line = line.strip()
        if not line or line.startswith("```"):
            continue
        parts = [p.strip().strip('"') for p in re.split(r",(?=(?:[^\"]*\"[^\"]*\")*[^\"]*$)", line)]
        if len(parts) == len(headers):
            rows.append(dict(zip(headers, parts)))
    return rows
