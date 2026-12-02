import base64
import json
import time
import urllib.error
import urllib.request
from io import BytesIO
from typing import Optional

from litellm import completion, image_generation
from PIL import Image

from flashi.core.logger import log
from flashi.core.models import AudioConfig, ModelConfig, PicturesConfig


def _sdnext_error(data: dict) -> str:
    for key in ("detail", "error", "errors"):
        if data.get(key):
            value = data[key]
            return value if isinstance(value, str) else json.dumps(value)

    info = data.get("info")
    if isinstance(info, str):
        try:
            info = json.loads(info)
        except json.JSONDecodeError:
            return info
    if isinstance(info, dict):
        for key in ("detail", "error", "errors"):
            if info.get(key):
                value = info[key]
                return value if isinstance(value, str) else json.dumps(value)
    return "SD.Next returned no image and no error details"


def complete_text(
    prompt: str,
    model_config: ModelConfig,
    response_format: Optional[dict] = None,
    log_context: str | None = None,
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
        prefix = f"{log_context} " if log_context else ""
        log(f"{prefix}tok_in={tok_in} tok_out={tok_out} time={elapsed:.1f}s")
    return raw_content or ""


def _generate_sdnext_image(
    prompt: str,
    model_config: ModelConfig,
    log_context: str | None = None,
) -> bytes:
    endpoint = f"{model_config.base_url.rstrip('/')}/sdapi/v1/txt2img"
    size = model_config.size if isinstance(model_config, PicturesConfig) else "512x512"
    width, height = map(int, size.split("x"))
    body = json.dumps({
        "prompt": prompt,
        "negative_prompt": "",
        "steps": model_config.steps if isinstance(model_config, PicturesConfig) else 30,
        "width": width,
        "height": height,
    }).encode()
    t0 = time.monotonic()
    req = urllib.request.Request(
        endpoint,
        data=body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req) as resp:
            data = json.loads(resp.read())
    except urllib.error.HTTPError as e:
        try:
            response = json.loads(e.read())
            detail = _sdnext_error(response)
        except (json.JSONDecodeError, UnicodeDecodeError):
            detail = e.reason
        raise RuntimeError(
            f"SD.Next request failed (HTTP {e.code}): {detail}. Endpoint: {endpoint}"
        ) from e
    except urllib.error.URLError as e:
        raise RuntimeError(
            f"Cannot reach SD.Next at {endpoint}: {e.reason}. "
            "Start SD.Next and confirm pictures.base_url in config.yaml."
        ) from e
    except json.JSONDecodeError as e:
        raise RuntimeError(
            f"SD.Next returned invalid JSON from {endpoint}. Check the SD.Next console."
        ) from e
    elapsed = time.monotonic() - t0
    if data.get("images"):
        img = base64.b64decode(data["images"][0])
        source = BytesIO(img)
        output = BytesIO()
        with Image.open(source) as image:
            image.save(output, format="WEBP")
        img = output.getvalue()
        prefix = f"{log_context} " if log_context else ""
        log(f"{prefix}sdnext img={len(img)}b time={elapsed:.1f}s")
        return img
    detail = _sdnext_error(data)
    raise RuntimeError(
        f"Image generation failed: {detail}. Endpoint: {endpoint}. "
        "Check the SD.Next console for an out-of-memory or model/resolution error, "
        "confirm a checkpoint is loaded, then retry."
    )


def generate_image(
    prompt: str,
    model_config: ModelConfig,
    log_context: str | None = None,
) -> bytes:
    if model_config.provider == "sdnext" or model_config.model == "sdnext":
        return _generate_sdnext_image(prompt, model_config, log_context)
    kwargs = {
        "model": model_config.full_model(),
        "prompt": prompt,
        "api_base": model_config.base_url,
        "size": model_config.size if isinstance(model_config, PicturesConfig) else "512x512",
    }
    if model_config.api_key:
        kwargs["api_key"] = model_config.api_key
    t0 = time.monotonic()
    resp = image_generation(**kwargs)
    elapsed = time.monotonic() - t0
    image_data = resp.data[0].b64_json
    usage = getattr(resp, "usage", None)
    tok_in = int(getattr(usage, "prompt_tokens", 0) or 0)
    tok_out = int(getattr(usage, "completion_tokens", 0) or 0)
    if image_data:
        prefix = f"{log_context} " if log_context else ""
        log(
            f"{prefix}tok_in={tok_in} tok_out={tok_out} "
            f"time={elapsed:.1f}s img={len(image_data)}b"
        )
        return base64.b64decode(image_data)
    raise ValueError("No image data returned")


def generate_speech(
    text: str,
    model_config: AudioConfig,
    lang: str | None = None,
    log_context: str | None = None,
) -> bytes:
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
    t0 = time.monotonic()
    with urllib.request.urlopen(req) as resp:
        audio = resp.read()
    elapsed = time.monotonic() - t0
    prefix = f"{log_context} " if log_context else ""
    log(f"{prefix}time={elapsed:.1f}s audio={len(audio)}b")
    return audio
