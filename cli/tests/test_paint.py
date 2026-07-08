import os
from unittest.mock import patch

import pytest

from flashi.core.csv_utils import write_csv
from flashi.commands.paint import run_paint


class TestRunPaint:
    @patch("flashi.commands.paint.generate_image")
    def test_generates_missing_images(self, mock_gen, tmp_project):
        mock_gen.return_value = b"webp_image_data"

        write_csv(os.path.join(tmp_project, "words.csv"), [
            {"word": "car", "category_code": "vehicles",
             "level_code": "beginner", "pictogram_prompt": "A red car"},
            {"word": "dog", "category_code": "animals",
             "level_code": "beginner", "pictogram_prompt": "A brown dog"},
        ])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_paint(force=False)
        finally:
            os.chdir(old_cwd)

        images_dir = os.path.join(tmp_project, "dist", "images")
        assert os.path.exists(os.path.join(images_dir, "car.webp"))
        assert os.path.exists(os.path.join(images_dir, "dog.webp"))
        assert mock_gen.call_count == 2

    @patch("flashi.commands.paint.generate_image")
    def test_skips_existing_images(self, mock_gen, tmp_project):
        mock_gen.return_value = b"webp_data"
        images_dir = os.path.join(tmp_project, "dist", "images")
        os.makedirs(images_dir, exist_ok=True)
        with open(os.path.join(images_dir, "car.webp"), "wb") as f:
            f.write(b"existing")

        write_csv(os.path.join(tmp_project, "words.csv"), [
            {"word": "car", "category_code": "vehicles",
             "level_code": "beginner", "pictogram_prompt": "A car"},
            {"word": "dog", "category_code": "animals",
             "level_code": "beginner", "pictogram_prompt": "A dog"},
        ])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_paint(force=False)
        finally:
            os.chdir(old_cwd)

        mock_gen.assert_called_once()

    @patch("flashi.commands.paint.generate_image")
    def test_force_regenerates_all(self, mock_gen, tmp_project):
        mock_gen.return_value = b"webp_data"
        images_dir = os.path.join(tmp_project, "dist", "images")
        os.makedirs(images_dir, exist_ok=True)
        with open(os.path.join(images_dir, "car.webp"), "wb") as f:
            f.write(b"existing")

        write_csv(os.path.join(tmp_project, "words.csv"), [
            {"word": "car", "category_code": "vehicles",
             "level_code": "beginner", "pictogram_prompt": "A car"},
        ])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_paint(force=True)
        finally:
            os.chdir(old_cwd)

        mock_gen.assert_called_once()
