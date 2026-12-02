import os
import time
from collections import deque

from flashi.core.config import load_config
from flashi.core.console import error, fatal, format_eta, info, success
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
        lang_name = lang_entry["name"]
        context = f"[{lang_id}] [audio]"
        translations_path = os.path.join(project_dir, "dist", lang_id, "dictionary.jsonl")
        if not os.path.exists(translations_path):
            error(f"[{lang_id}] No dictionary.jsonl found. Run 'flashi translate' first.")
            continue
        log(f"{context} Processing language: {lang_name}")

        translations = read_jsonl(translations_path)
        trans_by_sense = {t["sense_id"]: t for t in translations}
        log(f"{context} Loaded {len(translations)} translations")

        audio_dir = os.path.join(project_dir, "dist", lang_id, "audio")
        os.makedirs(audio_dir, exist_ok=True)
        log(f"{context} Audio directory: {audio_dir}")

        to_speak = []
        for w in words:
            if w["sense_id"] not in trans_by_sense:
                continue
            audio_path = os.path.join(audio_dir, f"{w['sense_id']}.mp3")
            exists = os.path.exists(audio_path)
            log(f"{context} '{w['sense_id']}.mp3' exists={exists}")
            if force or not exists:
                to_speak.append((w, trans_by_sense[w["sense_id"]]))

        log(f"{context} Audio files to generate: {len(to_speak)}")
        if not to_speak:
            info(f"[{lang_id}] All audio files exist (use --force to regenerate).")
            continue

        info(f"[{lang_id}] Generating {len(to_speak)} audio files...")
        times = deque(maxlen=50)
        for i, (w, t) in enumerate(to_speak, start=1):
            text = t.get("translation_with_article") or t.get("translation", "")
            request_context = f"{context} {i}/{len(to_speak)}"
            info(
                f"  {request_context} Speaking '{w['word']}' ({w['sense_id']}) "
                f"-> '{text}' (pending={len(to_speak) - i + 1})"
            )
            t0 = time.monotonic()
            audio_data = generate_speech(
                text,
                config.audio,
                lang=lang_id,
                log_context=request_context,
            )
            elapsed = time.monotonic() - t0
            audio_path = os.path.join(audio_dir, f"{w['sense_id']}.mp3")
            with open(audio_path, "wb") as f:
                f.write(audio_data)
            times.append(elapsed)
            avg = sum(times) / len(times)
            pending = len(to_speak) - i
            info(
                f"  {context} completed={i}/{len(to_speak)} pending={pending} "
                f"time={elapsed:.1f}s avg={avg:.1f}s/word "
                f"remaining={format_eta(avg * pending)}"
            )

        success(f"[{lang_id}] Generated {len(to_speak)} audio files in {audio_dir}")
