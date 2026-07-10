import click
from rich.console import Console

console = Console()


def info(msg: str):
    console.print(msg)


def success(msg: str):
    console.print(f"[green]{msg}[/green]")


def error(msg: str):
    console.print(f"[red]{msg}[/red]")


def warning(msg: str):
    console.print(f"[yellow]{msg}[/yellow]")


def fatal(msg: str):
    error(msg)
    raise click.Abort()


def step(title: str):
    console.rule(f"[bold]{title}[/bold]")


def inline(msg: str):
    console.print(msg, end="")


def format_eta(seconds: float) -> str:
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    if hours:
        return f"{hours}h {minutes:02d}m"
    return f"{minutes}m"
