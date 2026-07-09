from flashi.commands.translate import run_translate
from flashi.commands.speak import run_speak
from flashi.commands.paint import run_paint
from flashi.core.console import step
from flashi.core.logger import log


def run_update(force: bool, lang: str | None):
    log(f"Update started: force={force}, lang={lang}")

    step("Step 1/3: Translate")
    run_translate(force=force, lang=lang)

    step("Step 2/3: Speak")
    run_speak(force=force, lang=lang)

    step("Step 3/3: Paint")
    run_paint(force=force)

    log("Update complete")
