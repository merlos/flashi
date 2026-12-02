from flashi.core.console import console
from rich.markup import escape

_verbose = False


def set_verbose(v: bool):
    global _verbose
    _verbose = v


def is_verbose() -> bool:
    return _verbose


def log(msg: str):
    if _verbose:
        console.print(f"[dim][DEBUG][/dim] {escape(msg)}")
