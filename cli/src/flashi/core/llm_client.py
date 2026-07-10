import base64
import json
import time
import urllib.request
from typing import Optional

from litellm import completion, image_generation

from flashi.core.logger import log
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
    t0 = time.monotonic()
    resp = completion(**kwargs)
    elapsed = time.monotonic() - t0
    raw_content = resp.choices[0].message.content
    if not raw_content:
        log(f"LLM returned empty content. Full response:\n{resp}")
    usage = getattr(resp, "usage", None)
    tok_in = int(getattr(usage, "prompt_tokens", 0) or 0)
    tok_out = int(getattr(usage, "completion_tokens", 0) or 0)
    if raw_content:
        log(f"  tok_in={tok_in} tok_out={tok_out} time={elapsed:.1f}s")
    return raw_content or ""


def _generate_sdnext_image(prompt: str, model_config: ModelConfig) -> bytes:
    body = json.dumps({
        "prompt": prompt,
        "negative_prompt": "",
        "width": 512,
        "height": 512,
    }).encode()
    req = urllib.request.Request(
        f"{model_config.base_url.rstrip('/')}/sdapi/v1/txt2img",
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        data = json.loads(resp.read())
    if data.get("images"):
        return base64.b64decode(data["images"][0])
    raise ValueError("No image data returned from sdnext")


def generate_image(prompt: str, model_config: ModelConfig) -> bytes:
    if model_config.provider == "sdnext" or model_config.model == "sdnext":
        return _generate_sdnext_image(prompt, model_config)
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


def generate_speech(text: str, model_config: AudioConfig, lang: str | None = None) -> bytes:
    cfg = model_config.for_language(lang) if lang else model_config
    headers = {"Content-Type": "application/json"}
    if cfg.api_key:
        headers["Authorization"] = f"Bearer {cfg.api_key}"
    body = json.dumps({
        "model": cfg.model,
        "input": text,
        "voice": cfg.voice or "alloy",
        "response_format": "mp3",
    }).encode()
    req = urllib.request.Request(
        f"{cfg.base_url.rstrip('/')}/audio/speech",
        data=body,
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req) as resp:
        return resp.read()
