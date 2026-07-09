import base64
import json
import urllib.request
from typing import Optional

from litellm import completion, image_generation

from flashi.core.models import AudioConfig, ModelConfig


def complete_text(
    prompt: str,
    model_config: ModelConfig,
    response_format: Optional[dict] = None,
) -> str:
    kwargs = {
        "model": model_config.full_model(),
        "messages": [{"role": "user", "content": prompt}],
        "api_base": model_config.base_url,
    }
    if model_config.api_key:
        kwargs["api_key"] = model_config.api_key
    if response_format:
        kwargs["response_format"] = response_format
    resp = completion(**kwargs)
    return resp.choices[0].message.content or ""


def generate_image(prompt: str, model_config: ModelConfig) -> bytes:
    kwargs = {
        "model": model_config.full_model(),
        "prompt": prompt,
        "api_base": model_config.base_url,
    }
    if model_config.api_key:
        kwargs["api_key"] = model_config.api_key
    resp = image_generation(**kwargs)
    image_data = resp.data[0].b64_json
    if image_data:
        return base64.b64decode(image_data)
    raise ValueError("No image data returned")


def generate_speech(text: str, model_config: AudioConfig) -> bytes:
    headers = {"Content-Type": "application/json"}
    if model_config.api_key:
        headers["Authorization"] = f"Bearer {model_config.api_key}"
    body = json.dumps({
        "model": model_config.model,
        "input": text,
        "voice": model_config.voice or "alloy",
        "response_format": "mp3",
    }).encode()
    req = urllib.request.Request(
        f"{model_config.base_url.rstrip('/')}/audio/speech",
        data=body,
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        return resp.read()
