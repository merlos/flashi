"""Edge-case tests to reach 100% coverage."""
import json
import os
import sys
from unittest.mock import patch, MagicMock

import pytest

from flashi.core.csv_utils import write_csv, append_jsonl
from flashi.core.llm_client import generate_image, generate_speech
from flashi.core.models import ModelConfig
from flashi.commands.new_words import run_new_words
from flashi.commands.paint import run_paint
from flashi.commands.speak import run_speak
from flashi.commands.translate import run_translate
from flashi.commands.serve import run_serve

CAR = {"sense_id": "car-vehicle", "word": "car", "part_of_speech": "noun", "definition": "a road vehicle", "category_code": "vehicles", "level_code": "beginner", "image_prompt": "a car", "image_prompt_mode": "styled"}
DOG = {"sense_id": "dog-animal", "word": "dog", "part_of_speech": "noun", "definition": "a domesticated canine", "category_code": "animals", "level_code": "beginner", "image_prompt": "a dog", "image_prompt_mode": "styled"}
DOG_TRANSLATION = {"sense_id": "dog-animal", "word": "dog", "part_of_speech": "noun", "definition": "a domesticated canine", "category_code": "animals", "level_code": "beginner", "grammatical_gender": "masculine", "translation": "perro", "translation_with_article": "el perro"}


# --- llm_client.py line 36 (generate_image with api_key) ---

class TestGenerateImageWithApiKey:
    @patch("flashi.core.llm_client.image_generation")
    @patch("flashi.core.llm_client.base64")
    def test_with_api_key(self, mock_base64, mock_image_gen):
        mock_resp = MagicMock()
        mock_resp.data = [MagicMock()]
        mock_resp.data[0].b64_json = "dGVzdA=="
        mock_image_gen.return_value = mock_resp
        mock_base64.b64decode.return_value = b"test"

        cfg = ModelConfig(model="m", base_url="http://test", api_key="secret")
        result = generate_image("prompt", cfg)
        assert result == b"test"
        call_kwargs = mock_image_gen.call_args[1]
        assert call_kwargs["api_key"] == "secret"


# --- new_words.py line 71 (duplicates skipped message) ---

class TestNewWordsDuplicatesSkipped:
    @patch("flashi.commands.new_words.complete_text")
    def test_duplicates_skipped(self, mock_complete, tmp_project):
        mock_complete.return_value = (
            "sense_id,word,part_of_speech,definition,category_code,level_code,image_prompt,image_prompt_mode\n"
            "car-vehicle,car,noun,a road vehicle,vehicles,beginner,a car,styled\n"
            "truck-vehicle,truck,noun,a cargo vehicle,vehicles,beginner,a truck,styled\n"
        )
        from flashi.core.csv_utils import write_csv
        write_csv(os.path.join(tmp_project, "words.csv"), [CAR])
        write_csv(os.path.join(tmp_project, "dist", "categories.csv"),
                  [{"code": "vehicles"}])
        write_csv(os.path.join(tmp_project, "dist", "levels.csv"),
                  [{"code": "beginner"}])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_new_words(2)
        finally:
            os.chdir(old_cwd)

        words = read_csv_for_test(os.path.join(tmp_project, "words.csv"))
        assert len(words) == 2  # car (existing) + truck (new) = 2


# --- paint.py lines 27-28 (all images exist) ---

class TestPaintAllImagesExist:
    @patch("flashi.commands.paint.generate_image")
    def test_all_exist(self, mock_gen, tmp_project):
        images_dir = os.path.join(tmp_project, "dist", "images")
        os.makedirs(images_dir)
        write_csv(os.path.join(tmp_project, "words.csv"), [CAR])
        # create the image file
        with open(os.path.join(images_dir, "car-vehicle.webp"), "wb") as f:
            f.write(b"data")

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_paint(force=False)
        finally:
            os.chdir(old_cwd)

        mock_gen.assert_not_called()


# --- serve.py full coverage (mock server) ---

class TestServeFull:
    @patch("flashi.commands.serve.HTTPServer")
    @patch("flashi.commands.serve.os.path.isdir", return_value=True)
    @patch("flashi.commands.serve.os.chdir")
    def test_server_starts_and_stops(self, mock_chdir, mock_isdir, mock_httpserver):
        mock_server = MagicMock()
        mock_httpserver.return_value = mock_server
        mock_server.serve_forever.side_effect = KeyboardInterrupt()

        run_serve()

        mock_httpserver.assert_called_once()
        mock_server.serve_forever.assert_called_once()
        mock_server.shutdown.assert_called_once()


# --- speak.py line 38 (word not in translations, continue) ---

class TestSpeakWordNotTranslated:
    @patch("flashi.commands.speak.generate_speech")
    def test_skips_untranslated_word(self, mock_speech, tmp_project):
        mock_speech.return_value = b"mp3"
        write_csv(os.path.join(tmp_project, "words.csv"), [CAR, DOG])
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [
            {"id": "es", "name": "Español"},
        ])
        es_dir = os.path.join(tmp_project, "dist", "es")
        os.makedirs(es_dir)
        # Only translate dog, not car
        append_jsonl(os.path.join(es_dir, "dictionary.jsonl"), [DOG_TRANSLATION])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_speak(force=True, lang=None)
        finally:
            os.chdir(old_cwd)

        # Should only generate audio for dog, not car (which has no translation)
        mock_speech.assert_called_once()


# --- translate.py lines 58-60 (JSON parse failure) ---

class TestTranslateJsonParseFailure:
    @patch("flashi.commands.translate.warning")
    @patch("flashi.commands.translate.complete_text")
    def test_skips_on_json_error(self, mock_complete, mock_warning, tmp_project):
        mock_complete.return_value = "not valid json at all"

        write_csv(os.path.join(tmp_project, "words.csv"), [CAR])
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [
            {"id": "es", "name": "Español"},
        ])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_translate(force=True, lang="es")
        finally:
            os.chdir(old_cwd)

        out_path = os.path.join(tmp_project, "dist", "es", "dictionary.jsonl")
        assert not os.path.exists(out_path)
        assert mock_warning.call_args.args[0].startswith("[es] Warning:")


# --- cli.py command handlers (full invocation) ---

class TestCliHandlerCoverage:
    @patch("flashi.cli.run_translate")
    def test_translate_command(self, mock_run):
        from click.testing import CliRunner
        from flashi.cli import cli
        runner = CliRunner()
        result = runner.invoke(cli, ["translate", "--force", "--lang", "es", "--batch-size", "10"])
        assert result.exit_code == 0
        mock_run.assert_called_once_with(True, "es", 10)

    @patch("flashi.cli.run_paint")
    def test_paint_command(self, mock_run):
        from click.testing import CliRunner
        from flashi.cli import cli
        runner = CliRunner()
        result = runner.invoke(cli, ["paint", "--force"])
        assert result.exit_code == 0
        mock_run.assert_called_once_with(True, None, None, None)

    @patch("flashi.cli.run_speak")
    def test_speak_command(self, mock_run):
        from click.testing import CliRunner
        from flashi.cli import cli
        runner = CliRunner()
        result = runner.invoke(cli, ["speak", "--force", "--lang", "fr"])
        assert result.exit_code == 0
        mock_run.assert_called_once_with(True, "fr")

    @patch("flashi.cli.run_update")
    def test_update_command(self, mock_run):
        from click.testing import CliRunner
        from flashi.cli import cli
        runner = CliRunner()
        result = runner.invoke(cli, ["update", "--force"])
        assert result.exit_code == 0
        mock_run.assert_called_once_with(True, None)

    @patch("flashi.cli.run_serve")
    def test_serve_command(self, mock_run):
        from click.testing import CliRunner
        from flashi.cli import cli
        runner = CliRunner()
        result = runner.invoke(cli, ["serve"])
        assert result.exit_code == 0
        mock_run.assert_called_once()

    @patch("flashi.cli.run_doctor")
    def test_doctor_command(self, mock_run):
        from click.testing import CliRunner
        from flashi.cli import cli
        runner = CliRunner()
        result = runner.invoke(cli, ["doctor"])
        assert result.exit_code == 0
        mock_run.assert_called_once()


def read_csv_for_test(path):
    import csv
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


# --- cli.py main() and __main__.py ---

class TestMain:
    def test_main_module(self):
        import subprocess
        result = subprocess.run(
            [sys.executable, "-m", "flashi", "--help"],
            capture_output=True, text=True,
            cwd=os.path.dirname(os.path.dirname(__file__)),
        )
        assert result.returncode == 0
        assert "flashi" in result.stdout
