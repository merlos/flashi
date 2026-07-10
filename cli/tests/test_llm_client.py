import json
from unittest.mock import patch, MagicMock

import pytest

from flashi.core.llm_client import complete_text, generate_image, generate_speech
from flashi.core.models import AudioConfig, ModelConfig


MODEL_CONFIG = ModelConfig(model="test-model", base_url="http://test:11434")
AUDIO_CONFIG = AudioConfig(model="test-model", base_url="http://test:11434")


class TestCompleteText:
    @patch("flashi.core.llm_client.completion")
    def test_returns_content(self, mock_completion):
        mock_resp = MagicMock()
        mock_resp.choices = [MagicMock()]
        mock_resp.choices[0].message.content = "hello world"
        mock_completion.return_value = mock_resp

        result = complete_text("say hello", MODEL_CONFIG)
        assert result == "hello world"
        mock_completion.assert_called_once()

    @patch("flashi.core.llm_client.completion")
    def test_passes_response_format(self, mock_completion):
        mock_resp = MagicMock()
        mock_resp.choices = [MagicMock()]
        mock_resp.choices[0].message.content = '{"a": 1}'
        mock_completion.return_value = mock_resp

        result = complete_text("json", MODEL_CONFIG, response_format={"type": "json_object"})
        assert result == '{"a": 1}'
        call_kwargs = mock_completion.call_args[1]
        assert call_kwargs["response_format"] == {"type": "json_object"}

    @patch("flashi.core.llm_client.completion")
    def test_passes_api_key(self, mock_completion):
        mock_resp = MagicMock()
        mock_resp.choices = [MagicMock()]
        mock_resp.choices[0].message.content = "ok"
        mock_completion.return_value = mock_resp

        cfg = ModelConfig(model="m", base_url="http://test", api_key="secret123")
        complete_text("hi", cfg)
        call_kwargs = mock_completion.call_args[1]
        assert call_kwargs["api_key"] == "secret123"

    @patch("flashi.core.llm_client.completion")
    def test_handles_empty_response(self, mock_completion):
        mock_resp = MagicMock()
        mock_resp.choices = [MagicMock()]
        mock_resp.choices[0].message.content = ""
        mock_completion.return_value = mock_resp

        result = complete_text("say nothing", MODEL_CONFIG)
        assert result == ""


class TestGenerateImage:
    @patch("flashi.core.llm_client.image_generation")
    @patch("flashi.core.llm_client.base64")
    def test_returns_bytes(self, mock_base64, mock_image_gen):
        mock_resp = MagicMock()
        mock_resp.data = [MagicMock()]
        mock_resp.data[0].b64_json = "aW1hZ2U="
        mock_image_gen.return_value = mock_resp
        mock_base64.b64decode.return_value = b"image"

        result = generate_image("a cat", MODEL_CONFIG)
        assert result == b"image"
        mock_base64.b64decode.assert_called_with("aW1hZ2U=")

    @patch("flashi.core.llm_client.urllib.request.urlopen")
    @patch("flashi.core.llm_client.base64")
    def test_sdnext_provider(self, mock_base64, mock_urlopen):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({
            "images": ["aW1hZ2U="],
        }).encode()
        mock_urlopen.return_value.__enter__.return_value = mock_response
        mock_base64.b64decode.return_value = b"image"

        cfg = ModelConfig(model="sdnext", base_url="http://localhost:7860", provider="sdnext")
        result = generate_image("a cat", cfg)
        assert result == b"image"
        mock_base64.b64decode.assert_called_with("aW1hZ2U=")

        call_url = mock_urlopen.call_args[0][0].full_url
        assert "sdapi/v1/txt2img" in call_url

    @patch("flashi.core.llm_client.urllib.request.urlopen")
    def test_sdnext_no_image_data(self, mock_urlopen):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps({"images": []}).encode()
        mock_urlopen.return_value.__enter__.return_value = mock_response

        cfg = ModelConfig(model="sdnext", base_url="http://localhost:7860", provider="sdnext")
        with pytest.raises(ValueError, match="No image data returned from sdnext"):
            generate_image("a cat", cfg)

    @patch("flashi.core.llm_client.image_generation")
    def test_raises_on_no_image_data(self, mock_image_gen):
        mock_resp = MagicMock()
        mock_resp.data = [MagicMock()]
        mock_resp.data[0].b64_json = None
        mock_image_gen.return_value = mock_resp

        with pytest.raises(ValueError, match="No image data"):
            generate_image("a cat", MODEL_CONFIG)


class TestGenerateSpeech:
    @patch("flashi.core.llm_client.urllib.request.urlopen")
    @patch("flashi.core.llm_client.urllib.request.Request")
    def test_returns_audio_bytes(self, mock_request, mock_urlopen):
        mock_response = MagicMock()
        mock_response.read.return_value = b"audio_data"
        mock_urlopen.return_value.__enter__.return_value = mock_response

        result = generate_speech("hello", AUDIO_CONFIG)
        assert result == b"audio_data"

    @patch("flashi.core.llm_client.urllib.request.urlopen")
    @patch("flashi.core.llm_client.urllib.request.Request")
    def test_passes_api_key(self, mock_request, mock_urlopen):
        mock_response = MagicMock()
        mock_response.read.return_value = b"audio"
        mock_urlopen.return_value.__enter__.return_value = mock_response
        cfg = AudioConfig(model="tts-1", base_url="http://test", api_key="key123")

        generate_speech("hello", cfg)

        call_args = mock_request.call_args
        headers = call_args[1]["headers"]
        assert headers["Authorization"] == "Bearer key123"

    @patch("flashi.core.llm_client.urllib.request.urlopen")
    @patch("flashi.core.llm_client.urllib.request.Request")
    def test_uses_voice_from_config(self, mock_request, mock_urlopen):
        mock_response = MagicMock()
        mock_response.read.return_value = b"audio"
        mock_urlopen.return_value.__enter__.return_value = mock_response
        cfg = AudioConfig(model="tts-1", base_url="http://test", voice="af_bella")

        generate_speech("hello", cfg)

        call_body = json.loads(mock_request.call_args[1]["data"])
        assert call_body["voice"] == "af_bella"

    @patch("flashi.core.llm_client.urllib.request.urlopen")
    @patch("flashi.core.llm_client.urllib.request.Request")
    def test_lang_override_uses_language_specific_voice(self, mock_request, mock_urlopen):
        mock_response = MagicMock()
        mock_response.read.return_value = b"audio"
        mock_urlopen.return_value.__enter__.return_value = mock_response
        cfg = AudioConfig(
            model="tts-1", base_url="http://test", voice="af_bella",
            languages={"es": {"voice": "af_heart"}},
        )

        generate_speech("hola", cfg, lang="es")

        call_body = json.loads(mock_request.call_args[1]["data"])
        assert call_body["voice"] == "af_heart"

    @patch("flashi.core.llm_client.urllib.request.urlopen")
    @patch("flashi.core.llm_client.urllib.request.Request")
    def test_lang_without_override_uses_default_voice(self, mock_request, mock_urlopen):
        mock_response = MagicMock()
        mock_response.read.return_value = b"audio"
        mock_urlopen.return_value.__enter__.return_value = mock_response
        cfg = AudioConfig(
            model="tts-1", base_url="http://test", voice="af_bella",
            languages={"es": {"voice": "af_heart"}},
        )

        generate_speech("hola", cfg, lang="de")

        call_body = json.loads(mock_request.call_args[1]["data"])
        assert call_body["voice"] == "af_bella"
