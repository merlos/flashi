import functools

import click

from flashi.commands.doctor_cmd import run_doctor
from flashi.commands.init_cmd import run_init
from flashi.commands.new_words import run_new_words
from flashi.commands.translate import run_translate
from flashi.commands.paint import run_paint
from flashi.commands.speak import run_speak
from flashi.commands.update import run_update
from flashi.commands.serve import run_serve
from flashi.core.console import info
from flashi.core.logger import set_verbose


def with_verbose(f):
    @click.option("--verbose", "-v", is_flag=True, help="Enable verbose debug logging.")
    @functools.wraps(f)
    def wrapper(*args, **kwargs):
        verbose = kwargs.pop("verbose", False)
        set_verbose(verbose)
        return f(*args, **kwargs)
    return wrapper


@click.group(invoke_without_command=True)
@click.option("--verbose", "-v", is_flag=True, help="Enable verbose debug logging.")
@click.pass_context
def cli(ctx, verbose):
    """flashi - Gamified flashcard app for language learning."""
    set_verbose(verbose)
    if ctx.invoked_subcommand is None:
        info(cli.get_help(ctx))


@cli.command()
@click.argument("folder", type=str)
@with_verbose
def init(folder):
    """Initialize a new flashi project in FOLDER.

    Creates the project structure with default templates and config.

    Examples:

        flashi init ~/projects/my-languages

        flashi init ./my-cards
    """
    run_init(folder)


@cli.command(name="new")
@click.argument("words", type=int)
@with_verbose
def new_words(words):
    """Generate WORDS new vocabulary entries using AI.

    Reads existing categories, levels and words, calls the LLM
    to generate new words, deduplicates, and appends to words.csv.

    Examples:

        flashi new 50

        flashi new 100
    """
    run_new_words(words)


@cli.command()
@click.option("--force", is_flag=True, help="Regenerate all translations, ignoring existing ones.")
@click.option("--lang", type=str, default=None, help="Only translate for this language (e.g. 'es', 'fr').")
@click.option("--batch-size", type=click.IntRange(min=1), default=None, help="Words to translate per LLM request (overrides config).")
@with_verbose
def translate(force, lang, batch_size):
    """Translate words into target languages.

    Loads words.csv and generates missing translations for each
    language in dist/langs.csv. Outputs to dist/<lang>/dictionary.jsonl.

    Examples:

        flashi translate

        flashi translate --lang es

        flashi translate --force --lang fr

        flashi translate --batch-size 100
    """
    run_translate(force, lang, batch_size)


@cli.command()
@click.argument("sense_id", required=False)
@click.option("--force", is_flag=True, help="Regenerate all images.")
@click.option("--description", type=str, default=None, help="Replace the subject description and apply the configured style.")
@click.option("--prompt", "prompt_override", type=str, default=None, help="Replace the complete image prompt without applying the configured style.")
@with_verbose
def paint(sense_id, force, description, prompt_override):
    """Generate pictogram images for words.

    For each word sense without an existing image (or all with --force),
    generates an image using its image prompt and saves it under
    dist/images/<sense_id>.webp. Pass SENSE_ID to regenerate one image.

    Examples:

        flashi paint

        flashi paint --force

        flashi paint bank-financial --description "a bank teller helping a customer"

        flashi paint bank-financial --prompt "A watercolor bank at sunset"
    """
    if description is not None and prompt_override is not None:
        raise click.UsageError("--description and --prompt are mutually exclusive")
    run_paint(force, sense_id, description, prompt_override)


@cli.command()
@click.option("--force", is_flag=True, help="Regenerate all audio files.")
@click.option("--lang", type=str, default=None, help="Only generate audio for this language.")
@with_verbose
def speak(force, lang):
    """Generate audio pronunciations for translated words.

    Uses the translations from dist/<lang>/dictionary.jsonl to
    generate audio files at dist/<lang>/audio/<sense_id>.mp3.

    Examples:

        flashi speak

        flashi speak --lang es

        flashi speak --force --lang fr
    """
    run_speak(force, lang)


@cli.command()
@click.option("--force", is_flag=True, help="Regenerate all content.")
@click.option("--lang", type=str, default=None, help="Only update this language.")
@with_verbose
def update(force, lang):
    """Run translate, speak and paint in sequence.

    A convenience command that performs all generation steps.

    Examples:

        flashi update

        flashi update --force

        flashi update --lang es
    """
    run_update(force, lang)


@cli.command()
@with_verbose
def doctor():
    """Check LLM configuration and connectivity.

    Tests each configured LLM endpoint (text, pictures, audio)
    by making a simple request and validating the response.

    Useful for debugging connection issues with your LLM providers.

    Examples:

        flashi doctor
    """
    run_doctor()


@cli.command()
@with_verbose
def serve():
    """Start a local HTTP server for the dist/ folder.

    Serves all generated content (images, audio, dictionaries)
    at http://localhost:8000.

    Examples:

        flashi serve
    """
    run_serve()


def main():
    cli()


if __name__ == "__main__":
    main()
