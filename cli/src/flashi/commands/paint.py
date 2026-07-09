import os

from flashi.core.config import load_config
from flashi.core.console import info, success
from flashi.core.csv_utils import read_csv
from flashi.core.llm_client import generate_image
from flashi.core.logger import log
from flashi.core.template_loader import load_prompt_template


def run_paint(force: bool):
    project_dir = os.getcwd()
    config = load_config(project_dir)
    words = read_csv(os.path.join(project_dir, "words.csv"))
    images_dir = os.path.join(project_dir, "dist", "images")
    os.makedirs(images_dir, exist_ok=True)
    log(f"Images directory: {images_dir}")

    paint_template = load_prompt_template("paint.txt")

    to_generate = []
    for w in words:
        img_path = os.path.join(images_dir, f"{w['word']}.webp")
        exists = os.path.exists(img_path)
        log(f"  '{w['word']}.webp' exists={exists}")
        if force or not exists:
            to_generate.append(w)

    log(f"Words to paint: {len(to_generate)}")
    if not to_generate:
        info("All images already exist (use --force to regenerate).")
        return

    info(f"Generating {len(to_generate)} images...")
    for w in to_generate:
        prompt = paint_template.format(
            base_prompt=config.pictures.base_prompt,
            pictogram_prompt=w.get("pictogram_prompt", ""),
        )
        log(f"  Prompt for '{w['word']}': {prompt[:80]}...")
        info(f"  Painting '{w['word']}'...")
        image_data = generate_image(prompt, config.pictures)
        img_path = os.path.join(images_dir, f"{w['word']}.webp")
        with open(img_path, "wb") as f:
            f.write(image_data)
        log(f"  Saved {len(image_data)} bytes")

    success(f"Generated {len(to_generate)} images in {images_dir}")
