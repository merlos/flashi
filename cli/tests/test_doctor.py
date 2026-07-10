import os
from unittest.mock import patch

import click
import pytest

from flashi.commands.doctor_cmd import run_doctor


class TestRunDoctor:
    def test_fails_without_config(self):
        with patch("os.path.exists", return_value=False):
            with pytest.raises(click.Abort):
                run_doctor()

    @patch("flashi.commands.doctor_cmd.complete_text")
    @patch("flashi.commands.doctor_cmd.generate_image")
    @patch("flashi.commands.doctor_cmd.generate_speech")
    def test_all_ok(self, mock_speech, mock_image, mock_text, tmp_project):
        mock_text.side_effect = ["OK", "English, Spanish, French, German"]
        mock_image.return_value = b"x" * 200
        mock_speech.return_value = b"x" * 200

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            run_doctor()
        finally:
            os.chdir(old_cwd)

        assert mock_text.call_count == 2
        mock_image.assert_called_once()
        mock_speech.assert_called_once()

    @patch("flashi.commands.doctor_cmd.complete_text")
    @patch("flashi.commands.doctor_cmd.generate_image")
    @patch("flashi.commands.doctor_cmd.generate_speech")
    def test_text_fails(self, mock_speech, mock_image, mock_text, tmp_project):
        mock_text.return_value = "SORRY"
        mock_image.return_value = b"x" * 200
        mock_speech.return_value = b"x" * 200

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            with pytest.raises(click.Abort):
                run_doctor()
        finally:
            os.chdir(old_cwd)

    @patch("flashi.commands.doctor_cmd.complete_text")
    @patch("flashi.commands.doctor_cmd.generate_image")
    @patch("flashi.commands.doctor_cmd.generate_speech")
    def test_image_fails(self, mock_speech, mock_image, mock_text, tmp_project):
        mock_text.return_value = "OK"
        mock_image.return_value = b"small"
        mock_speech.return_value = b"x" * 200

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            with pytest.raises(click.Abort):
                run_doctor()
        finally:
            os.chdir(old_cwd)

    @patch("flashi.commands.doctor_cmd.complete_text")
    @patch("flashi.commands.doctor_cmd.generate_image")
    @patch("flashi.commands.doctor_cmd.generate_speech")
    def test_audio_fails(self, mock_speech, mock_image, mock_text, tmp_project):
        mock_text.return_value = "OK"
        mock_image.return_value = b"x" * 200
        mock_speech.return_value = b"small"

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            with pytest.raises(click.Abort):
                run_doctor()
        finally:
            os.chdir(old_cwd)

    @patch("flashi.commands.doctor_cmd.complete_text")
    @patch("flashi.commands.doctor_cmd.generate_image")
    @patch("flashi.commands.doctor_cmd.generate_speech")
    def test_text_raises_exception(self, mock_speech, mock_image, mock_text, tmp_project):
        mock_text.side_effect = ConnectionError("Connection refused")
        mock_image.return_value = b"x" * 200
        mock_speech.return_value = b"x" * 200

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            with pytest.raises(click.Abort):
                run_doctor()
        finally:
            os.chdir(old_cwd)

    @patch("flashi.commands.doctor_cmd.complete_text")
    @patch("flashi.commands.doctor_cmd.generate_image")
    @patch("flashi.commands.doctor_cmd.generate_speech")
    def test_image_raises_exception(self, mock_speech, mock_image, mock_text, tmp_project):
        mock_text.return_value = "OK"
        mock_image.side_effect = ValueError("No image data returned")
        mock_speech.return_value = b"x" * 200

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            with pytest.raises(click.Abort):
                run_doctor()
        finally:
            os.chdir(old_cwd)

    @patch("flashi.commands.doctor_cmd.complete_text")
    @patch("flashi.commands.doctor_cmd.generate_image")
    @patch("flashi.commands.doctor_cmd.generate_speech")
    def test_audio_raises_exception(self, mock_speech, mock_image, mock_text, tmp_project):
        mock_text.return_value = "OK"
        mock_image.return_value = b"x" * 200
        mock_speech.side_effect = ConnectionError("Connection refused")

        old_cwd = os.getcwd()
        os.chdir(tmp_project)
        try:
            with pytest.raises(click.Abort):
                run_doctor()
        finally:
            os.chdir(old_cwd)
