import os
import shutil

from flashi.core.config import Config, ModelConfig, PicturesConfig, write_config
from flashi.core.console import fatal, success
from flashi.core.logger import log
from flashi.core.models import AudioConfig
from flashi.core.template_loader import TEMPLATES_DIR


def run_init(project_dir: str):
    if os.path.exists(project_dir):
        fatal(f"Error: folder '{project_dir}' already exists")

    dist_dir = os.path.join(project_dir, "dist")
    os.makedirs(dist_dir)
    log(f"Created dist directory: {dist_dir}")

    for name in ("langs.csv", "categories.csv", "levels.csv"):
        src = os.path.join(TEMPLATES_DIR, name)
        dst = os.path.join(dist_dir, name)
        shutil.copy2(src, dst)
        log(f"Copied template: {name}")

    src = os.path.join(TEMPLATES_DIR, "words.csv")
    dst = os.path.join(project_dir, "words.csv")
    shutil.copy2(src, dst)
    log("Copied words.csv template")

    config = Config(
        text=ModelConfig(model="qwen3.6:35b", base_url="http://localhost:11434"),
        pictures=PicturesConfig(
            model="sdnext",
            base_url="http://localhost:7860",
            base_prompt="A simple flat vector illustration suitable for a flashcard app, white background, no text: ",
            provider="sdnext",
        ),
        audio=AudioConfig(model="tts-1", base_url="https://api.openai.com/v1", voice="alloy"),
    )
    write_config(project_dir, config)
    log("Wrote default config.yaml")

    success(f"Initialized flashi project in {project_dir}")
