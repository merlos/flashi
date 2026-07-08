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
word,category_code,level_code,pictogram_prompt
cat,animals,beginner,A cat
dog,animals,beginner,A dog
"""
        result = _parse_csv_from_text(text)
        assert len(result) == 2
        assert result[0]["word"] == "cat"
        assert result[1]["word"] == "dog"

    def test_handles_no_csv_block(self):
        result = _parse_csv_from_text("No CSV here")
        assert result == []

    def test_skips_code_blocks(self):
        text = """word,category_code,level_code,pictogram_prompt
```cat,animals,beginner,A cat```"""
        result = _parse_csv_from_text(text)
        assert len(result) == 0

    def test_handles_quoted_fields(self):
        text = """word,category_code,level_code,pictogram_prompt
"big,red_car",vehicles,beginner,"A big, red car"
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
            "word,category_code,level_code,pictogram_prompt\n"
            "newcar,vehicles,beginner,A new car\n"
            "newdog,animals,beginner,A new dog\n"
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
            "word,category_code,level_code,pictogram_prompt\n"
            "existingcar,vehicles,beginner,A car\n"
        )
        from flashi.core.csv_utils import write_csv
        write_csv(os.path.join(tmp_project, "words.csv"),
                  [{"word": "existingcar", "category_code": "vehicles",
                    "level_code": "beginner", "pictogram_prompt": "A car"}])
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
