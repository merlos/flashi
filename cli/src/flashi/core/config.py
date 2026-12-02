import copy
import os
from pathlib import Path

import yaml

from flashi.core.models import AudioConfig, Config, ModelConfig, PicturesConfig

DEFAULT_CONFIG = {
    "text": {
        "model": "qwen3.6:35b",
        "base_url": "http://localhost:11434",
        "api_key": None,
    },
    "pictures": {
        "model": "sdnext",
        "base_url": "http://localhost:7860",
        "api_key": None,
        "base_prompt": "A simple flat vector illustration suitable for a flashcard app, white background, no text: ",
        "provider": "sdnext",
        "steps": 30,
        "size": "512x512",
    },
    "audio": {
        "model": "kokoro",
        "base_url": "http://localhost:8880/v1",
        "api_key": None,
        "voice": "af_bella",
    },
    "translate": {
        "batch_size": 50,
    },
}


def load_config(project_dir: str) -> Config:
    path = os.path.join(project_dir, "config.yaml")
    if not os.path.exists(path):
        return Config.from_dict(DEFAULT_CONFIG)
    with open(path) as f:
        raw = yaml.safe_load(f) or {}
    merged = copy.deepcopy(DEFAULT_CONFIG)
    for key in ("text", "pictures", "audio", "translate"):
        if key in raw:
            merged[key].update(raw[key])
    return Config.from_dict(merged)


def write_config(project_dir: str, config: Config):
    path = os.path.join(project_dir, "config.yaml")
    with open(path, "w") as f:
        yaml.dump(_config_to_dict(config), f, default_flow_style=False)


def _config_to_dict(config: Config) -> dict:
    d = {}
    for section in ("text", "pictures", "audio"):
        cfg = getattr(config, section)
        d[section] = {
            "model": cfg.model,
            "base_url": cfg.base_url,
        }
        if cfg.api_key:
            d[section]["api_key"] = cfg.api_key
        if cfg.provider:
            d[section]["provider"] = cfg.provider
        if isinstance(cfg, PicturesConfig):
            if cfg.base_prompt:
                d[section]["base_prompt"] = cfg.base_prompt
            d[section]["steps"] = cfg.steps
            d[section]["size"] = cfg.size
        if isinstance(cfg, AudioConfig):
            if cfg.voice:
                d[section]["voice"] = cfg.voice
            d[section]["languages"] = cfg.languages
    d["translate"] = {"batch_size": config.translate.batch_size}
    return d
