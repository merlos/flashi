import os
from unittest.mock import patch

import click
import pytest
from click.testing import CliRunner

from flashi.cli import cli
from flashi.commands.new_words import run_new_words, _parse_csv_from_text


class TestParseCsvFromText:
    def test_parses_csv_block(self):
        text = """Here are the words:
sense_id,word,part_of_speech,definition,category_code,level_code,image_prompt,image_prompt_mode
cat-animal,cat,noun,a small feline,animals,beginner,a cat,styled
dog-animal,dog,noun,a domesticated canine,animals,beginner,a dog,styled
"""
        result = _parse_csv_from_text(text)
        assert len(result) == 2
        assert result[0]["word"] == "cat"
        assert result[1]["word"] == "dog"

    def test_handles_no_csv_block(self):
        result = _parse_csv_from_text("No CSV here")
        assert result == []

    def test_skips_code_blocks(self):
        text = """sense_id,word,part_of_speech,definition,category_code,level_code,image_prompt,image_prompt_mode
```cat-animal,cat,noun,a small feline,animals,beginner,a cat,styled```"""
        result = _parse_csv_from_text(text)
        assert len(result) == 0

    def test_handles_quoted_fields(self):
        text = """sense_id,word,part_of_speech,definition,category_code,level_code,image_prompt,image_prompt_mode
big-red-car,"big,red_car",noun,a car,vehicles,beginner,"a big, red car",styled
"""
        result = _parse_csv_from_text(text)
        assert len(result) == 1
        assert result[0]["word"] == "big,red_car"

    def test_empty_text(self):
        assert _parse_csv_from_text("") == []


class TestRunNewWords:
    @patch("flashi.commands.new_words.complete_text")
    def test_generates_and_appends(self, mock_complete, tmp_project):
        mock_complete.return_value = (
            "sense_id,word,part_of_speech,definition,category_code,level_code,image_prompt,image_prompt_mode\n"
            "new-car,newcar,noun,a new car,vehicles,beginner,a new car,styled\n"
            "new-dog,newdog,noun,a new dog,animals,beginner,a new dog,styled\n"
        )
        # Create words.csv and dist files
        from flashi.core.csv_utils import write_csv
        write_csv(os.path.join(tmp_project, "words.csv"), [])
        write_csv(os.path.join(tmp_project, "dist", "categories.csv"),
                  [{"code": "vehicles"}, {"code": "animals"}])
        write_csv(os.path.join(tmp_project, "dist", "levels.csv"),
                  [{"code": "beginner"}])

        # Need to chdir for cwd-based detection
        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_new_words(2)
        finally:
            os.chdir(old_cwd)

        words = _read_csv_for_test(os.path.join(tmp_project, "words.csv"))
        assert len(words) == 2

    @patch("flashi.commands.new_words.complete_text")
    def test_deduplicates_existing(self, mock_complete, tmp_project):
        mock_complete.return_value = (
            "sense_id,word,part_of_speech,definition,category_code,level_code,image_prompt,image_prompt_mode\n"
            "existing-car,existingcar,noun,a car,vehicles,beginner,a car,styled\n"
        )
        from flashi.core.csv_utils import write_csv
        write_csv(os.path.join(tmp_project, "words.csv"),
                  [{"sense_id": "existing-car", "word": "existingcar", "part_of_speech": "noun",
                    "definition": "a car", "category_code": "vehicles", "level_code": "beginner",
                    "image_prompt": "a car", "image_prompt_mode": "styled"}])
        write_csv(os.path.join(tmp_project, "dist", "categories.csv"),
                  [{"code": "vehicles"}])
        write_csv(os.path.join(tmp_project, "dist", "levels.csv"),
                  [{"code": "beginner"}])

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_new_words(1)
        finally:
            os.chdir(old_cwd)

        words = _read_csv_for_test(os.path.join(tmp_project, "words.csv"))
        assert len(words) == 1  # duplicate removed

    def test_fails_on_no_parseable_output(self, tmp_project):
        with patch("flashi.commands.new_words.complete_text") as mock:
            mock.return_value = "No CSV here"
            from flashi.core.csv_utils import write_csv
            write_csv(os.path.join(tmp_project, "words.csv"), [])
            write_csv(os.path.join(tmp_project, "dist", "categories.csv"),
                      [{"code": "vehicles"}])
            write_csv(os.path.join(tmp_project, "dist", "levels.csv"),
                      [{"code": "beginner"}])

            old_cwd = os.getcwd()
            os.chdir(tmp_project)
            try:
                with pytest.raises(click.Abort):
                    run_new_words(5)
            finally:
                os.chdir(old_cwd)


class TestNewWordsCli:
    def test_cli_new_words(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["new", "10"])
        # Should fail because not inside a project with proper files
        assert result.exit_code != 0


def _read_csv_for_test(path):
    import csv
    with open(path, newline="") as f:
        return list(csv.DictReader(f))
