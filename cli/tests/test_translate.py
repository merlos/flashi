import json
import os
from unittest.mock import patch

import click
import pytest

from flashi.core.csv_utils import write_csv, append_jsonl
from flashi.commands.translate import run_translate, _extract_json

CAR = {
    "sense_id": "car-vehicle", "word": "car", "part_of_speech": "noun",
    "definition": "a road vehicle", "category_code": "vehicles",
    "level_code": "beginner", "image_prompt": "a red car", "image_prompt_mode": "styled",
}

CAR_TRANSLATION = {
    "sense_id": "car-vehicle", "word": "car", "part_of_speech": "noun",
    "definition": "a road vehicle", "category_code": "vehicles", "level_code": "beginner",
    "grammatical_gender": "masculine", "translation": "coche",
    "translation_with_article": "el coche",
}


class TestExtractJson:
    def test_extracts_json_object(self):
        text = "Some text\n{\"key\": \"value\"}\nmore text"
        assert _extract_json(text) == '{"key": "value"}'

    def test_returns_original_if_no_braces(self):
        assert _extract_json("no json here") == "no json here"

    def test_handles_nested_braces(self):
        text = 'outer {"a": {"b": "c"}} tail'
        result = _extract_json(text)
        assert '"a": {"b": "c"}' in result


class TestRunTranslate:
    @patch("flashi.commands.translate.info")
    @patch("flashi.commands.translate.complete_text")
    def test_translates_new_words(self, mock_complete, mock_info, tmp_project):
        mock_complete.return_value = json.dumps([{
            "sense_id": "car-vehicle",
            "translation": "coche",
            "translation_with_article": "el coche",
            "grammatical_gender": "masculine",
        }])

        write_csv(os.path.join(tmp_project, "words.csv"), [CAR])
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [
            {"id": "es", "name": "Español"},
        ])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_translate(force=False, lang=None)
        finally:
            os.chdir(old_cwd)

        out_path = os.path.join(tmp_project, "dist", "es", "dictionary.jsonl")
        assert os.path.exists(out_path)
        with open(out_path) as f:
            entries = [json.loads(line) for line in f]
        assert len(entries) == 1
        assert entries[0]["word"] == "car"
        assert entries[0]["sense_id"] == "car-vehicle"
        assert entries[0]["translation"] == "coche"
        messages = [call.args[0] for call in mock_info.call_args_list]
        assert any("[es] [translation] words 1-1/1 (pending=1)" in msg for msg in messages)
        assert any(
            "[es] [translation] completed=1/1 pending=0" in msg
            and "avg=" in msg
            and "remaining=0s" in msg
            for msg in messages
        )

    @patch("flashi.commands.translate.complete_text")
    def test_skips_existing_without_force(self, mock_complete, tmp_project):
        write_csv(os.path.join(tmp_project, "words.csv"), [CAR])
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [
            {"id": "es", "name": "Español"},
        ])

        out_dir = os.path.join(tmp_project, "dist", "es")
        os.makedirs(out_dir, exist_ok=True)
        append_jsonl(os.path.join(out_dir, "dictionary.jsonl"), [CAR_TRANSLATION])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_translate(force=False, lang=None)
        finally:
            os.chdir(old_cwd)

        mock_complete.assert_not_called()

    @patch("flashi.commands.translate.complete_text")
    def test_force_regenerates_all(self, mock_complete, tmp_project):
        mock_complete.return_value = json.dumps([{
            "sense_id": "car-vehicle",
            "translation": "coche2",
            "translation_with_article": "el coche",
            "grammatical_gender": "masculine",
        }])
        write_csv(os.path.join(tmp_project, "words.csv"), [CAR])
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [
            {"id": "es", "name": "Español"},
        ])

        out_dir = os.path.join(tmp_project, "dist", "es")
        os.makedirs(out_dir, exist_ok=True)
        append_jsonl(os.path.join(out_dir, "dictionary.jsonl"), [CAR_TRANSLATION])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_translate(force=True, lang=None)
        finally:
            os.chdir(old_cwd)

        mock_complete.assert_called_once()

    @patch("flashi.commands.translate.complete_text")
    def test_verbs_never_keep_articles(self, mock_complete, tmp_project):
        mock_complete.return_value = json.dumps([{
            "sense_id": "sing-perform",
            "translation": "cantar",
            "translation_with_article": "el cantar",
            "grammatical_gender": "masculine",
        }])
        word = {**CAR, "sense_id": "sing-perform", "word": "sing", "part_of_speech": "verb",
                "definition": "to produce music with the voice", "image_prompt": "a person singing"}
        write_csv(os.path.join(tmp_project, "words.csv"), [word])
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [{"id": "es", "name": "Español"}])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_translate(force=False, lang=None)
        finally:
            os.chdir(old_cwd)

        with open(os.path.join(tmp_project, "dist", "es", "dictionary.jsonl")) as f:
            entry = json.loads(f.readline())
        assert entry["translation"] == "cantar"
        assert entry["translation_with_article"] is None
        assert entry["grammatical_gender"] is None

    @patch("flashi.commands.translate.complete_text")
    def test_cli_batch_size_overrides_config(self, mock_complete, tmp_project, sample_words):
        translations = {
            "car-vehicle": "coche",
            "dog-animal": "perro",
            "house-home": "casa",
        }

        def complete(prompt, _config, **_kwargs):
            sense_ids = [sense_id for sense_id in translations if sense_id in prompt]
            return json.dumps([
                {
                    "sense_id": sense_id,
                    "translation": translations[sense_id],
                    "translation_with_article": f"el {translations[sense_id]}",
                    "grammatical_gender": "masculine",
                }
                for sense_id in sense_ids
            ])

        mock_complete.side_effect = complete
        write_csv(os.path.join(tmp_project, "words.csv"), sample_words)
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [{"id": "es", "name": "Español"}])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_translate(force=False, lang=None, batch_size=2)
        finally:
            os.chdir(old_cwd)

        assert mock_complete.call_count == 2
        first_prompt = mock_complete.call_args_list[0].args[0]
        second_prompt = mock_complete.call_args_list[1].args[0]
        assert "car-vehicle" in first_prompt and "dog-animal" in first_prompt
        assert "house-home" not in first_prompt
        assert "house-home" in second_prompt
        with open(os.path.join(tmp_project, "dist", "es", "dictionary.jsonl")) as f:
            entries = [json.loads(line) for line in f]
        assert [entry["sense_id"] for entry in entries] == [
            "car-vehicle", "dog-animal", "house-home",
        ]

    def test_invalid_lang_fails(self, tmp_project):
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [])
        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            with pytest.raises(click.Abort):
                run_translate(force=False, lang="xx")
        finally:
            os.chdir(old_cwd)

    @patch("flashi.commands.translate.warning")
    @patch("flashi.commands.translate.complete_text", return_value="[]")
    def test_missing_translation_warning_includes_language(
        self, mock_complete, mock_warning, tmp_project
    ):
        write_csv(os.path.join(tmp_project, "words.csv"), [CAR])
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [
            {"id": "es", "name": "Español"},
        ])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_translate(force=False, lang="es")
        finally:
            os.chdir(old_cwd)

        mock_warning.assert_called_once()
        assert mock_warning.call_args.args[0].startswith("[es] Warning:")
