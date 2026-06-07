"""Command-line interface for sage."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import typer
from rich.console import Console

from .config import Settings
from .core import Assistant, Notebook

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    except (AttributeError, ValueError):
        pass

app = typer.Typer(
    help="sage — a terminal second brain: keep notes, search them, ask an AI.",
    no_args_is_help=True,
    add_completion=False,
)
console = Console()


def _notebook() -> Notebook:
    s = Settings.from_env()
    return Notebook(s.db_path, top_k=s.top_k)


@app.command()
def add(paths: list[Path] = typer.Argument(..., help="Note files (text/markdown) to add.")) -> None:
    """Add notes to your second brain."""
    nb = _notebook()
    total = 0
    for path in paths:
        if not path.is_file():
            console.print(f"[yellow]skip[/yellow] {path} (not a file)")
            continue
        title, n = nb.add_file(path)
        total += n
        console.print(f"[green]+[/green] {title}: {n} chunk(s)")
    console.print(f"[bold]Added {total} chunk(s).[/bold]")


@app.command()
def ask(question: str = typer.Argument(..., help="Your question.")) -> None:
    """Ask a question over your notes (one-shot)."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        console.print("[yellow]No ANTHROPIC_API_KEY — using llmkit's offline mock provider.[/yellow]")
    s = Settings.from_env()
    answer = Assistant(_notebook(), model=s.model).ask(question)
    console.print(f"\n{answer.text}\n")
    for src in answer.sources:
        console.print(f"  [cyan][{src.n}][/cyan] {src.title} — {src.snippet}")


@app.command()
def notes() -> None:
    """List your notes."""
    rows = _notebook().notes()
    if not rows:
        console.print("[yellow]No notes yet. Add some with 'sage add'.[/yellow]")
        return
    for title, n in rows:
        console.print(f"  {title} — [cyan]{n}[/cyan] chunk(s)")


@app.command()
def reset() -> None:
    """Delete all notes."""
    _notebook().reset()
    console.print("[green]Notebook cleared.[/green]")


@app.command()
def tui() -> None:
    """Launch the terminal UI."""
    from .app import SageApp

    s = Settings.from_env()
    nb = Notebook(s.db_path, top_k=s.top_k)
    SageApp(Assistant(nb, model=s.model), nb).run()


if __name__ == "__main__":
    app()
