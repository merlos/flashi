from unittest.mock import patch

from flashi.commands.update import run_update


class TestRunUpdate:
    @patch("flashi.commands.update.run_translate")
    @patch("flashi.commands.update.run_speak")
    @patch("flashi.commands.update.run_paint")
    def test_runs_all_three_steps(self, mock_paint, mock_speak, mock_translate):
        run_update(force=True, lang="es")
        mock_translate.assert_called_once_with(force=True, lang="es")
        mock_speak.assert_called_once_with(force=True, lang="es")
        mock_paint.assert_called_once_with(force=True)

    @patch("flashi.commands.update.run_translate")
    @patch("flashi.commands.update.run_speak")
    @patch("flashi.commands.update.run_paint")
    def test_passes_force_flag(self, mock_paint, mock_speak, mock_translate):
        run_update(force=False, lang=None)
        mock_translate.assert_called_once_with(force=False, lang=None)
        mock_speak.assert_called_once_with(force=False, lang=None)
        mock_paint.assert_called_once_with(force=False)
