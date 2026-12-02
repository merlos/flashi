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

    existing_senses = ", ".join(
        f"{w['sense_id']}: {w['word']} ({w['part_of_speech']}), {w['definition']}"
        for w in existing_words
    ) if existing_words else "none"
    existing_senses = existing_senses[:4000]  # avoid huge prompts

    prompt = load_prompt_template("new_words.txt").format(
        categories=", ".join(categories),
        levels=", ".join(levels),
        existing_senses=existing_senses or "none",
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
        sense_id = row.get("sense_id", "").strip().lower()
        w = row.get("word", "").strip().lower()
        part_of_speech = row.get("part_of_speech", "").strip().lower()
        definition = row.get("definition", "").strip()
        cat = row.get("category_code", "").strip()
        lvl = row.get("level_code", "").strip()
        image_prompt = row.get("image_prompt", "").strip()
        image_prompt_mode = row.get("image_prompt_mode", "").strip().lower()
        if (
            re.fullmatch(r"[a-z0-9]+(?:[-_][a-z0-9]+)*", sense_id)
            and w
            and part_of_speech in {"noun", "verb", "adjective"}
            and definition
            and cat in categories
            and lvl in levels
            and image_prompt
            and image_prompt_mode == "styled"
        ):
            valid.append({
                "sense_id": sense_id,
                "word": w,
                "part_of_speech": part_of_speech,
                "definition": definition,
                "category_code": cat,
                "level_code": lvl,
                "image_prompt": image_prompt,
                "image_prompt_mode": image_prompt_mode,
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
        if line.strip().startswith("sense_id"):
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
