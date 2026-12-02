import os
import time
from collections import deque

from flashi.core.config import load_config
from flashi.core.console import fatal, format_eta, info, success
from flashi.core.csv_utils import read_csv, write_csv
from flashi.core.llm_client import generate_image
from flashi.core.logger import log
from flashi.core.template_loader import load_prompt_template


def run_paint(
    force: bool,
    sense_id: str | None = None,
    description: str | None = None,
    prompt_override: str | None = None,
):
    project_dir = os.getcwd()
    config = load_config(project_dir)
    words = read_csv(os.path.join(project_dir, "words.csv"))
    if (description is not None or prompt_override is not None) and sense_id is None:
        fatal("Error: --description and --prompt require a SENSE_ID")

    if sense_id is not None:
        matches = [w for w in words if w["sense_id"] == sense_id]
        if not matches:
            fatal(f"Error: word sense '{sense_id}' not found in words.csv")
        words = matches

    if description is not None or prompt_override is not None:
        selected = words[0]
        selected["image_prompt"] = description if description is not None else prompt_override
        selected["image_prompt_mode"] = "styled" if description is not None else "full"
        all_words = read_csv(os.path.join(project_dir, "words.csv"))
        for word in all_words:
            if word["sense_id"] == sense_id:
                word.update(selected)
                break
        write_csv(os.path.join(project_dir, "words.csv"), all_words)
    images_dir = os.path.join(project_dir, "dist", "images")
    context = "[images]"
    os.makedirs(images_dir, exist_ok=True)
    log(f"{context} Images directory: {images_dir}")

    paint_template = load_prompt_template("paint.txt")

    to_generate = []
    for w in words:
        img_path = os.path.join(images_dir, f"{w['sense_id']}.webp")
        exists = os.path.exists(img_path)
        log(f"{context} '{w['sense_id']}.webp' exists={exists}")
        if force or sense_id is not None or not exists:
            to_generate.append(w)

    log(f"{context} Images to generate: {len(to_generate)}")
    if not to_generate:
        info("All images already exist (use --force to regenerate).")
        return

    info(f"Generating {len(to_generate)} images...")
    times = deque(maxlen=50)
    for i, w in enumerate(to_generate):
        if w["image_prompt_mode"] == "full":
            prompt = w["image_prompt"]
        else:
            prompt = paint_template.format(
                base_prompt=config.pictures.base_prompt,
                image_prompt=w["image_prompt"],
                definition=w["definition"],
            ).rstrip("\n")
        current = i + 1
        request_context = f"{context} {current}/{len(to_generate)}"
        log(f"{request_context} Prompt for '{w['sense_id']}': {prompt}")
        info(
            f"  {request_context} Painting '{w['word']}' ({w['sense_id']}) "
            f"(pending={len(to_generate) - i})"
        )
        t0 = time.monotonic()
        try:
            image_data = generate_image(prompt, config.pictures, log_context=request_context)
        except Exception as e:
            fatal(
                f"Image generation failed for '{w['word']}' ({w['sense_id']}):\n"
                f"{e}\n"
                f"Retry this image with: flashi paint {w['sense_id']}"
            )
        elapsed = time.monotonic() - t0
        img_path = os.path.join(images_dir, f"{w['sense_id']}.webp")
        with open(img_path, "wb") as f:
            f.write(image_data)
        times.append(elapsed)
        avg = sum(times) / len(times)
        pending = len(to_generate) - current
        info(
            f"  {context} completed={current}/{len(to_generate)} pending={pending} "
            f"time={elapsed:.1f}s avg={avg:.1f}s/image "
            f"remaining={format_eta(avg * pending)}"
        )

    success(f"Generated {len(to_generate)} images in {images_dir}")
