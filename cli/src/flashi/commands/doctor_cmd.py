import os

import click

from flashi.core.config import load_config
from flashi.core.console import error, inline, success
from flashi.core.llm_client import complete_text, generate_image, generate_speech
from flashi.core.logger import log


def run_doctor():
    project_dir = os.getcwd()
    config_path = os.path.join(project_dir, "config.yaml")
    if not os.path.exists(config_path):
        error("FAIL  No config.yaml found in current directory")
        error("       Run 'flashi init <folder>' first.")
        raise click.Abort()

    config = load_config(project_dir)
    log(f"Config loaded: text={config.text.full_model()}, pictures={config.pictures.full_model()}, audio={config.audio.full_model()}")
    all_ok = True

    inline(f"Testing text ({config.text.full_model()} @ {config.text.base_url})... ")
    try:
        result = complete_text("Say exactly: OK", config.text)
        log(f"Text LLM response: {result[:100]}")
        if result.strip().upper() == "OK":
            success("OK")
        else:
            error("FAIL")
            error(f"       Response did not contain 'OK': {result[:100]}")
            all_ok = False
    except Exception as e:
        error("FAIL")
        error(f"       {e}")
        all_ok = False

    inline("Checking supported languages... ")
    try:
        result = complete_text(
            "List the languages you support. Answer as a comma-separated list of language names only, nothing else.",
            config.text,
        )
        langs = [l.strip() for l in result.split(",") if l.strip()]
        success(", ".join(langs))
    except Exception as e:
        error("FAIL")
        error(f"       {e}")
        all_ok = False

    inline(f"Testing pictures ({config.pictures.full_model()} @ {config.pictures.base_url})... ")
    try:
        image_data = generate_image("A red circle on white background", config.pictures)
        log(f"Image data size: {len(image_data)} bytes")
        if len(image_data) > 100:
            success("OK")
        else:
            error("FAIL")
            error(f"       Image data too small ({len(image_data)} bytes)")
            all_ok = False
    except Exception as e:
        error("FAIL")
        error(f"       {e}")
        all_ok = False

    inline(f"Testing audio ({config.audio.full_model()} @ {config.audio.base_url})... ")
    try:
        audio_data = generate_speech("Hello", config.audio)
        log(f"Audio data size: {len(audio_data)} bytes")
        if len(audio_data) > 100:
            success("OK")
        else:
            error("FAIL")
            error(f"       Audio data too small ({len(audio_data)} bytes)")
            all_ok = False
    except Exception as e:
        error("FAIL")
        error(f"       {e}")
        all_ok = False

    if all_ok:
        success("\nAll checks passed!")
    else:
        error("\nSome checks failed. Check your config.yaml and LLM endpoints.")
        raise click.Abort()
