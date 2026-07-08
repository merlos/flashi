import json
import os
from unittest.mock import patch

import click
import pytest

from flashi.core.csv_utils import write_csv, append_jsonl
from flashi.commands.speak import run_speak


class TestRunSpeak:
    @patch("flashi.commands.speak.generate_speech")
    def test_generates_audio_for_translated_words(self, mock_speech, tmp_project):
        mock_speech.return_value = b"mp3_audio"

        write_csv(os.path.join(tmp_project, "words.csv"), [
            {"word": "car", "category_code": "vehicles",
             "level_code": "beginner", "pictogram_prompt": "A car"},
        ])
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [
            {"id": "es", "name": "Español"},
        ])

        es_dir = os.path.join(tmp_project, "dist", "es")
        os.makedirs(es_dir, exist_ok=True)
        append_jsonl(os.path.join(es_dir, "dictionary.jsonl"), [
            {"word": "car", "category_code": "vehicles", "level_code": "beginner",
             "genre": "masculine", "translation": "coche", "translation_with_article": "el coche"},
        ])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_speak(force=False, lang=None)
        finally:
            os.chdir(old_cwd)

        audio_path = os.path.join(tmp_project, "dist", "es", "audio", "car.mp3")
        assert os.path.exists(audio_path)
        mock_speech.assert_called_once()

    @patch("flashi.commands.speak.generate_speech")
    def test_skips_existing_audio(self, mock_speech, tmp_project):
        write_csv(os.path.join(tmp_project, "words.csv"), [
            {"word": "car", "category_code": "vehicles",
             "level_code": "beginner", "pictogram_prompt": "A car"},
        ])
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [
            {"id": "es", "name": "Español"},
        ])

        es_dir = os.path.join(tmp_project, "dist", "es")
        audio_dir = os.path.join(es_dir, "audio")
        os.makedirs(audio_dir, exist_ok=True)
        with open(os.path.join(audio_dir, "car.mp3"), "wb") as f:
            f.write(b"existing")
        append_jsonl(os.path.join(es_dir, "dictionary.jsonl"), [
            {"word": "car", "category_code": "vehicles", "level_code": "beginner",
             "genre": "masculine", "translation": "coche", "translation_with_article": "el coche"},
        ])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_speak(force=False, lang=None)
        finally:
            os.chdir(old_cwd)

        mock_speech.assert_not_called()

    @patch("flashi.commands.speak.generate_speech")
    def test_skips_words_without_translations(self, mock_speech, tmp_project):
        write_csv(os.path.join(tmp_project, "words.csv"), [
            {"word": "car", "category_code": "vehicles",
             "level_code": "beginner", "pictogram_prompt": "A car"},
        ])
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [
            {"id": "es", "name": "Español"},
        ])

        # No dictionary.jsonl for es
        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_speak(force=False, lang=None)
        finally:
            os.chdir(old_cwd)

        mock_speech.assert_not_called()

    def test_invalid_lang_fails(self, tmp_project):
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [])
        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            with pytest.raises(click.Abort):
                run_speak(force=False, lang="xx")
        finally:
            os.chdir(old_cwd)
