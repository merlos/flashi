import json
import os
from unittest.mock import patch

import click
import pytest

from flashi.core.csv_utils import write_csv, append_jsonl
from flashi.commands.translate import run_translate, _extract_json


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
    @patch("flashi.commands.translate.complete_text")
    def test_translates_new_words(self, mock_complete, tmp_project):
        mock_complete.return_value = json.dumps({
            "translation": "coche",
            "translation_with_article": "el coche",
            "genre": "masculine",
        })

        write_csv(os.path.join(tmp_project, "words.csv"), [
            {"word": "car", "category_code": "vehicles",
             "level_code": "beginner", "pictogram_prompt": "A red car"},
        ])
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
        assert entries[0]["translation"] == "coche"

    @patch("flashi.commands.translate.complete_text")
    def test_skips_existing_without_force(self, mock_complete, tmp_project):
        write_csv(os.path.join(tmp_project, "words.csv"), [
            {"word": "car", "category_code": "vehicles",
             "level_code": "beginner", "pictogram_prompt": "A car"},
        ])
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [
            {"id": "es", "name": "Español"},
        ])

        out_dir = os.path.join(tmp_project, "dist", "es")
        os.makedirs(out_dir, exist_ok=True)
        append_jsonl(os.path.join(out_dir, "dictionary.jsonl"), [
            {"word": "car", "category_code": "vehicles", "level_code": "beginner",
             "genre": "masculine", "translation": "coche", "translation_with_article": "el coche"},
        ])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_translate(force=False, lang=None)
        finally:
            os.chdir(old_cwd)

        mock_complete.assert_not_called()

    @patch("flashi.commands.translate.complete_text")
    def test_force_regenerates_all(self, mock_complete, tmp_project):
        mock_complete.return_value = json.dumps({
            "translation": "coche2",
            "translation_with_article": "el coche",
            "genre": "masculine",
        })
        write_csv(os.path.join(tmp_project, "words.csv"), [
            {"word": "car", "category_code": "vehicles",
             "level_code": "beginner", "pictogram_prompt": "A car"},
        ])
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [
            {"id": "es", "name": "Español"},
        ])

        out_dir = os.path.join(tmp_project, "dist", "es")
        os.makedirs(out_dir, exist_ok=True)
        append_jsonl(os.path.join(out_dir, "dictionary.jsonl"), [
            {"word": "car", "category_code": "vehicles", "level_code": "beginner",
             "genre": "masculine", "translation": "coche", "translation_with_article": "el coche"},
        ])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_translate(force=True, lang=None)
        finally:
            os.chdir(old_cwd)

        mock_complete.assert_called_once()

    def test_invalid_lang_fails(self, tmp_project):
        write_csv(os.path.join(tmp_project, "dist", "langs.csv"), [])
        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            with pytest.raises(click.Abort):
                run_translate(force=False, lang="xx")
        finally:
            os.chdir(old_cwd)
