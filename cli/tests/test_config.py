import os
import tempfile

import yaml

from flashi.core.config import load_config, write_config, DEFAULT_CONFIG
from flashi.core.models import AudioConfig, Config, ModelConfig, PicturesConfig


class TestLoadConfig:
    def test_no_config_file_returns_defaults(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg = load_config(tmpdir)
            assert cfg.text.model == DEFAULT_CONFIG["text"]["model"]
            assert cfg.pictures.base_prompt == DEFAULT_CONFIG["pictures"]["base_prompt"]
            assert cfg.pictures.steps == 30
            assert cfg.pictures.size == "512x512"
            assert cfg.audio.model == DEFAULT_CONFIG["audio"]["model"]
            assert cfg.audio.voice == DEFAULT_CONFIG["audio"]["voice"]
            assert cfg.translate.batch_size == 50

    def test_loads_and_merges(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            custom = {
                "text": {"model": "custom-model", "base_url": "http://custom"},
                "translate": {"batch_size": 25},
                "pictures": {"steps": 12, "size": "768x512"},
            }
            with open(os.path.join(tmpdir, "config.yaml"), "w") as f:
                yaml.dump(custom, f)
            cfg = load_config(tmpdir)
            assert cfg.text.model == "custom-model"
            assert cfg.text.base_url == "http://custom"
            assert cfg.translate.batch_size == 25
            assert cfg.pictures.steps == 12
            assert cfg.pictures.size == "768x512"
            # Unset fields fall back to defaults
            assert cfg.pictures.base_prompt == DEFAULT_CONFIG["pictures"]["base_prompt"]

    def test_empty_config_file_returns_defaults(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with open(os.path.join(tmpdir, "config.yaml"), "w") as f:
                yaml.dump({}, f)
            cfg = load_config(tmpdir)
            assert cfg.text.model == DEFAULT_CONFIG["text"]["model"]


class TestWriteConfig:
    def test_writes_and_reads_back(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg = Config(
                text=ModelConfig(model="m1", base_url="http://m1", api_key="key1"),
                pictures=PicturesConfig(model="m2", base_url="http://m2", base_prompt="bp: ", steps=12, size="768x512"),
                audio=AudioConfig(model="m3", base_url="http://m3"),
            )
            write_config(tmpdir, cfg)
            loaded = load_config(tmpdir)
            assert loaded.text.model == "m1"
            assert loaded.text.api_key == "key1"
            assert loaded.pictures.base_prompt == "bp: "
            assert loaded.pictures.steps == 12
            assert loaded.pictures.size == "768x512"
            assert loaded.audio.model == "m3"
            assert loaded.audio.voice == "alloy"
            assert loaded.translate.batch_size == 50

    def test_writes_and_reads_back_with_languages(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            cfg = Config(
                text=ModelConfig(model="m1", base_url="http://m1"),
                pictures=PicturesConfig(model="m2", base_url="http://m2"),
                audio=AudioConfig(
                    model="m3", base_url="http://m3", voice="af_bella",
                    languages={"es": {"voice": "af_heart"}, "fr": {"voice": "alloy"}},
                ),
            )
            write_config(tmpdir, cfg)
            loaded = load_config(tmpdir)
            assert loaded.audio.languages["es"]["voice"] == "af_heart"
            assert loaded.audio.languages["fr"]["voice"] == "alloy"
            assert loaded.audio.voice == "af_bella"
            assert loaded.pictures.steps == 30
            assert loaded.pictures.size == "512x512"
