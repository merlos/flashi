import os
import tempfile

import pytest


@pytest.fixture
def tmp_project():
    """Create a temporary flashi project directory."""
    with tempfile.TemporaryDirectory() as tmpdir:
        dist_dir = os.path.join(tmpdir, "dist")
        os.makedirs(dist_dir)
        # Create default config
        import yaml
        config = {
            "text": {"model": "test-model", "base_url": "http://test:11434"},
            "pictures": {
                "model": "test-sd",
                "base_url": "http://test:7860",
                "base_prompt": "test base prompt: ",
            },
            "audio": {"model": "tts-1", "base_url": "http://test:8000", "voice": "alloy"},
        }
        with open(os.path.join(tmpdir, "config.yaml"), "w") as f:
            yaml.dump(config, f)
        yield tmpdir


@pytest.fixture
def sample_words():
    return [
        {"word": "car", "category_code": "vehicles", "level_code": "beginner", "pictogram_prompt": "A red car"},
        {"word": "dog", "category_code": "animals", "level_code": "beginner", "pictogram_prompt": "A brown dog"},
        {"word": "house", "category_code": "home", "level_code": "beginner", "pictogram_prompt": "A white house"},
    ]
