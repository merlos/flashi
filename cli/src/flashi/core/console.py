import click
from rich.console import Console
from rich.markup import escape

console = Console()


def info(msg: str):
    console.print(msg, markup=False)


def success(msg: str):
    console.print(f"[green]{escape(msg)}[/green]")


def error(msg: str):
    console.print(f"[red]{escape(msg)}[/red]")


def warning(msg: str):
    console.print(f"[yellow]{escape(msg)}[/yellow]")


def fatal(msg: str):
    error(msg)
    raise click.Abort()


def step(title: str):
    console.rule(f"[bold]{escape(title)}[/bold]")


def inline(msg: str):
    console.print(msg, end="", markup=False)


def format_eta(seconds: float) -> str:
    if seconds < 60:
        return f"{max(0, round(seconds))}s"
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    if hours:
        return f"{hours}h {minutes:02d}m"
    return f"{minutes}m"
