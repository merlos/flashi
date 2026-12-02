import os
import shutil

from flashi.core.console import fatal, success
from flashi.core.logger import log
from flashi.core.template_loader import TEMPLATES_DIR


_CONFIG_TEMPLATE = """\
text:
  model: qwen3.6:35b
  base_url: http://localhost:11434
  api_key: null

translate:
  batch_size: 50

pictures:
  model: sdnext
  base_url: http://localhost:7860
  api_key: null
  base_prompt: "A simple flat vector illustration suitable for a flashcard, isolated on a white background, no text. Subject: "
  provider: sdnext
  size: 512x512

audio:
  model: tts-1
  base_url: https://api.openai.com/v1
  api_key: null
  voice: alloy

  # Per-language audio overrides (optional):
  # Uncomment and configure per language to override voice, model, base_url, etc.
  # languages:
  #   es:
  #     voice: af_heart
  #   fr:
  #     model: tts-1
  #     base_url: https://api.openai.com/v1
  #     voice: alloy
  #     api_key: sk-...
"""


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

    config_path = os.path.join(project_dir, "config.yaml")
    with open(config_path, "w") as f:
        f.write(_CONFIG_TEMPLATE)
    log("Wrote default config.yaml")

    success(f"Initialized flashi project in {project_dir}")
