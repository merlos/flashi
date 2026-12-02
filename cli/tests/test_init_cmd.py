import os
import tempfile

import click
import pytest
from click.testing import CliRunner

from flashi.cli import cli
from flashi.commands.init_cmd import run_init
from flashi.core.config import load_config


class TestRunInit:
    def test_creates_project_structure(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project_dir = os.path.join(tmpdir, "myproject")
            run_init(project_dir)

            assert os.path.isdir(os.path.join(project_dir, "dist"))
            assert os.path.isfile(os.path.join(project_dir, "words.csv"))
            assert os.path.isfile(os.path.join(project_dir, "config.yaml"))
            assert os.path.isfile(os.path.join(project_dir, "dist", "langs.csv"))
            assert os.path.isfile(os.path.join(project_dir, "dist", "categories.csv"))
            assert os.path.isfile(os.path.join(project_dir, "dist", "levels.csv"))
            assert load_config(project_dir).pictures.size == "512x512"

    def test_fails_if_folder_exists(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            with pytest.raises(click.Abort):
                run_init(tmpdir)

    def test_words_csv_has_content(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project_dir = os.path.join(tmpdir, "myproject")
            run_init(project_dir)

            with open(os.path.join(project_dir, "words.csv")) as f:
                content = f.read()
            assert "sense_id,word,part_of_speech,definition,category_code,level_code,image_prompt,image_prompt_mode" in content
            assert "car" in content

    def test_langs_csv_has_expected(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            project_dir = os.path.join(tmpdir, "myproject")
            run_init(project_dir)

            with open(os.path.join(project_dir, "dist", "langs.csv")) as f:
                content = f.read()
            assert "en,English" in content
            assert "es,Español" in content


class TestInitCli:
    def test_cli_init(self):
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmpdir:
            project_dir = os.path.join(tmpdir, "testproj")
            result = runner.invoke(cli, ["init", project_dir])
            assert result.exit_code == 0
            assert os.path.isdir(project_dir)

    def test_cli_init_existing_fails(self):
        runner = CliRunner()
        with tempfile.TemporaryDirectory() as tmpdir:
            result = runner.invoke(cli, ["init", tmpdir])
            assert result.exit_code != 0
            assert "already exists" in result.output
