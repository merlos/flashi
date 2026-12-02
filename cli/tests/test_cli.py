from click.testing import CliRunner

from flashi.cli import cli


class TestCli:
    def test_help(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["--help"])
        assert result.exit_code == 0
        assert "flashi" in result.output
        for cmd in ["init", "new", "translate", "paint", "speak", "update", "serve", "doctor"]:
            assert cmd in result.output

    def test_init_help(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["init", "--help"])
        assert result.exit_code == 0
        assert "FOLDER" in result.output
        assert "Initialize" in result.output

    def test_new_help(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["new", "--help"])
        assert result.exit_code == 0
        assert "WORDS" in result.output

    def test_translate_help(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["translate", "--help"])
        assert result.exit_code == 0
        assert "--force" in result.output
        assert "--lang" in result.output
        assert "--batch-size" in result.output

    def test_paint_help(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["paint", "--help"])
        assert result.exit_code == 0
        assert "--force" in result.output

    def test_speak_help(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["speak", "--help"])
        assert result.exit_code == 0
        assert "--lang" in result.output

    def test_update_help(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["update", "--help"])
        assert result.exit_code == 0
        assert "--force" in result.output

    def test_serve_help(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["serve", "--help"])
        assert result.exit_code == 0
        assert "HTTP" in result.output or "serve" in result.output

    def test_doctor_help(self):
        runner = CliRunner()
        result = runner.invoke(cli, ["doctor", "--help"])
        assert result.exit_code == 0
        assert "LLM" in result.output or "doctor" in result.output
