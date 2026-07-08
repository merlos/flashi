import click

from flashi.commands.translate import run_translate
from flashi.commands.speak import run_speak
from flashi.commands.paint import run_paint


def run_update(force: bool, lang: str | None):
    click.echo("=== Step 1/3: Translate ===")
    run_translate(force=force, lang=lang)

    click.echo("\n=== Step 2/3: Speak ===")
    run_speak(force=force, lang=lang)

    click.echo("\n=== Step 3/3: Paint ===")
    run_paint(force=force)
