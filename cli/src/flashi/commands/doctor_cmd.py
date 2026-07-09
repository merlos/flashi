import os

import click

from flashi.core.config import load_config
from flashi.core.llm_client import complete_text, generate_image, generate_speech


def run_doctor():
    project_dir = os.getcwd()
    config_path = os.path.join(project_dir, "config.yaml")
    if not os.path.exists(config_path):
        click.echo("FAIL  No config.yaml found in current directory")
        click.echo("       Run 'flashi init <folder>' first.")
        raise click.Abort()

    config = load_config(project_dir)
    all_ok = True

    # Test text LLM
    click.echo(f"Testing text ({config.text.model})... ", nl=False)
    try:
        result = complete_text("Say exactly: OK", config.text)
        if result.strip().upper() == "OK":
            click.echo("OK")
        else:
            click.echo("FAIL")
            click.echo(f"       Response did not contain 'OK': {result[:100]}")
            all_ok = False
    except Exception as e:
        click.echo("FAIL")
        click.echo(f"       {e}")
        all_ok = False

    # Test pictures LLM
    click.echo(f"Testing pictures ({config.pictures.model})... ", nl=False)
    try:
        image_data = generate_image("A red circle on white background", config.pictures)
        if len(image_data) > 100:
            click.echo("OK")
        else:
            click.echo("FAIL")
            click.echo(f"       Image data too small ({len(image_data)} bytes)")
            all_ok = False
    except Exception as e:
        click.echo("FAIL")
        click.echo(f"       {e}")
        all_ok = False

    # Test audio LLM
    click.echo(f"Testing audio ({config.audio.model})... ", nl=False)
    try:
        audio_data = generate_speech("Hello", config.audio)
        if len(audio_data) > 100:
            click.echo("OK")
        else:
            click.echo("FAIL")
            click.echo(f"       Audio data too small ({len(audio_data)} bytes)")
            all_ok = False
    except Exception as e:
        click.echo("FAIL")
        click.echo(f"       {e}")
        all_ok = False

    if all_ok:
        click.echo("\nAll checks passed!")
    else:
        click.echo("\nSome checks failed. Check your config.yaml and LLM endpoints.")
        raise click.Abort()
