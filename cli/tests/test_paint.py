import os
from unittest.mock import patch

import click
import pytest

from flashi.core.csv_utils import read_csv, write_csv
from flashi.commands.paint import run_paint

CAR = {
    "sense_id": "car-vehicle", "word": "car", "part_of_speech": "noun",
    "definition": "a road vehicle", "category_code": "vehicles", "level_code": "beginner",
    "image_prompt": "a red car", "image_prompt_mode": "styled",
}
DOG = {
    "sense_id": "dog-animal", "word": "dog", "part_of_speech": "noun",
    "definition": "a domesticated canine", "category_code": "animals", "level_code": "beginner",
    "image_prompt": "a brown dog", "image_prompt_mode": "styled",
}


class TestRunPaint:
    @patch("flashi.commands.paint.info")
    @patch("flashi.commands.paint.log")
    @patch("flashi.commands.paint.generate_image")
    def test_generates_missing_images(self, mock_gen, mock_log, mock_info, tmp_project):
        mock_gen.return_value = b"webp_image_data"

        write_csv(os.path.join(tmp_project, "words.csv"), [CAR, DOG])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_paint(force=False)
        finally:
            os.chdir(old_cwd)

        images_dir = os.path.join(tmp_project, "dist", "images")
        assert os.path.exists(os.path.join(images_dir, "car-vehicle.webp"))
        assert os.path.exists(os.path.join(images_dir, "dog-animal.webp"))
        assert mock_gen.call_count == 2
        assert mock_gen.call_args_list[0].args[0] == (
            "test base prompt: a red car\n\n"
            "Definition (for context, not text to render): a road vehicle"
        )
        assert mock_gen.call_args_list[1].args[0] == (
            "test base prompt: a brown dog\n\n"
            "Definition (for context, not text to render): a domesticated canine"
        )
        assert mock_gen.call_args_list[0].kwargs["log_context"] == "[images] 1/2"
        debug_messages = [call.args[0] for call in mock_log.call_args_list]
        assert "[images] 'car-vehicle.webp' exists=False" in debug_messages
        messages = [call.args[0] for call in mock_info.call_args_list]
        assert any("[images] 1/2 Painting" in msg and "pending=2" in msg for msg in messages)
        assert any(
            "[images] completed=2/2 pending=0" in msg
            and "avg=" in msg
            and "remaining=0s" in msg
            for msg in messages
        )

    @patch("flashi.commands.paint.generate_image")
    def test_skips_existing_images(self, mock_gen, tmp_project):
        mock_gen.return_value = b"webp_data"
        images_dir = os.path.join(tmp_project, "dist", "images")
        os.makedirs(images_dir, exist_ok=True)
        with open(os.path.join(images_dir, "car-vehicle.webp"), "wb") as f:
            f.write(b"existing")

        write_csv(os.path.join(tmp_project, "words.csv"), [CAR, DOG])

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
        with open(os.path.join(images_dir, "car-vehicle.webp"), "wb") as f:
            f.write(b"existing")

        write_csv(os.path.join(tmp_project, "words.csv"), [CAR])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_paint(force=True)
        finally:
            os.chdir(old_cwd)

        mock_gen.assert_called_once()

    @patch("flashi.commands.paint.generate_image")
    def test_targeted_description_uses_style_and_persists(self, mock_gen, tmp_project):
        mock_gen.return_value = b"webp_data"
        write_csv(os.path.join(tmp_project, "words.csv"), [CAR, DOG])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_paint(False, "car-vehicle", "a blue car")
        finally:
            os.chdir(old_cwd)

        mock_gen.assert_called_once()
        assert mock_gen.call_args.args[0] == (
            "test base prompt: a blue car\n\n"
            "Definition (for context, not text to render): a road vehicle"
        )
        words = read_csv(os.path.join(tmp_project, "words.csv"))
        assert words[0]["image_prompt"] == "a blue car"
        assert words[0]["image_prompt_mode"] == "styled"

    @patch("flashi.commands.paint.log")
    @patch("flashi.commands.paint.generate_image")
    def test_full_prompt_does_not_add_style(self, mock_gen, mock_log, tmp_project):
        mock_gen.return_value = b"webp_data"
        write_csv(os.path.join(tmp_project, "words.csv"), [CAR])
        prompt = "watercolor car " + "with detailed scenery " * 10

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_paint(False, "car-vehicle", prompt_override=prompt)
        finally:
            os.chdir(old_cwd)

        assert mock_gen.call_args.args[0] == prompt
        mock_log.assert_any_call(f"[images] 1/1 Prompt for 'car-vehicle': {prompt}")
        words = read_csv(os.path.join(tmp_project, "words.csv"))
        assert words[0]["image_prompt_mode"] == "full"

    @patch("flashi.commands.paint.generate_image")
    def test_generation_failure_has_targeted_retry_command(self, mock_gen, tmp_project):
        mock_gen.side_effect = RuntimeError("No model loaded")
        write_csv(os.path.join(tmp_project, "words.csv"), [CAR])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            with patch("flashi.commands.paint.fatal", side_effect=click.Abort()) as mock_fatal:
                with pytest.raises(click.Abort):
                    run_paint(force=False)
        finally:
            os.chdir(old_cwd)

        message = mock_fatal.call_args.args[0]
        assert "No model loaded" in message
        assert "flashi paint car-vehicle" in message
