import json
import os
from unittest.mock import patch

import click
import pytest

from flashi.core.csv_utils import write_csv, append_jsonl
from flashi.commands.speak import run_speak

CAR = {
    "sense_id": "car-vehicle", "word": "car", "part_of_speech": "noun",
    "definition": "a road vehicle", "category_code": "vehicles", "level_code": "beginner",
    "image_prompt": "a car", "image_prompt_mode": "styled",
}
CAR_TRANSLATION = {
    "sense_id": "car-vehicle", "word": "car", "part_of_speech": "noun",
    "definition": "a road vehicle", "category_code": "vehicles", "level_code": "beginner",
    "grammatical_gender": "masculine", "translation": "coche",
    "translation_with_article": "el coche",
}


class TestRunSpeak:
    @patch("flashi.commands.speak.info")
    @patch("flashi.commands.speak.log")
    @patch("flashi.commands.speak.generate_speech")
    def test_generates_audio_for_translated_words(
        self, mock_speech, mock_log, mock_info, tmp_project
    ):
        mock_speech.return_value = b"mp3_audio"

        write_csv(os.path.join(tmp_project, "words.csv"), [CAR])
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [
            {"id": "es", "name": "Español"},
        ])

        es_dir = os.path.join(tmp_project, "dist", "es")
        os.makedirs(es_dir, exist_ok=True)
        append_jsonl(os.path.join(es_dir, "dictionary.jsonl"), [CAR_TRANSLATION])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_speak(force=False, lang=None)
        finally:
            os.chdir(old_cwd)

        audio_path = os.path.join(tmp_project, "dist", "es", "audio", "car-vehicle.mp3")
        assert os.path.exists(audio_path)
        mock_speech.assert_called_once()
        assert mock_speech.call_args.kwargs["log_context"] == "[es] [audio] 1/1"
        debug_messages = [call.args[0] for call in mock_log.call_args_list]
        assert "[es] [audio] 'car-vehicle.mp3' exists=False" in debug_messages
        messages = [call.args[0] for call in mock_info.call_args_list]
        assert any("[es] [audio] 1/1 Speaking" in msg and "pending=1" in msg for msg in messages)
        assert any(
            "[es] [audio] completed=1/1 pending=0" in msg
            and "avg=" in msg
            and "remaining=0s" in msg
            for msg in messages
        )

    @patch("flashi.commands.speak.generate_speech")
    def test_skips_existing_audio(self, mock_speech, tmp_project):
        write_csv(os.path.join(tmp_project, "words.csv"), [CAR])
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [
            {"id": "es", "name": "Español"},
        ])

        es_dir = os.path.join(tmp_project, "dist", "es")
        audio_dir = os.path.join(es_dir, "audio")
        os.makedirs(audio_dir, exist_ok=True)
        with open(os.path.join(audio_dir, "car-vehicle.mp3"), "wb") as f:
            f.write(b"existing")
        append_jsonl(os.path.join(es_dir, "dictionary.jsonl"), [CAR_TRANSLATION])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_speak(force=False, lang=None)
        finally:
            os.chdir(old_cwd)

        mock_speech.assert_not_called()

    @patch("flashi.commands.speak.generate_speech")
    def test_skips_words_without_translations(self, mock_speech, tmp_project):
        write_csv(os.path.join(tmp_project, "words.csv"), [CAR])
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
