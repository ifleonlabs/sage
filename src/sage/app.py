"""The Textual TUI: a notes sidebar, an answer log, and an ask box.

The heavy lifting lives in :mod:`sage.core`; this is a thin, async shell. The
LLM call runs in a worker thread so the interface stays responsive.
"""

from __future__ import annotations

import asyncio

from rich.markup import escape
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical
from textual.widgets import Footer, Header, Input, Label, ListItem, ListView, RichLog

from .core import Assistant, Notebook


class SageApp(App):
    CSS = """
    #notes { width: 34; border-right: solid $panel; }
    #right { width: 1fr; }
    #log { height: 1fr; padding: 0 1; }
    #ask { dock: bottom; }
    """
    BINDINGS = [
        ("ctrl+q", "quit", "Quit"),
        ("ctrl+r", "refresh_notes", "Refresh"),
    ]
    TITLE = "sage"

    def __init__(self, assistant: Assistant, notebook: Notebook) -> None:
        super().__init__()
        self.assistant = assistant
        self.notebook = notebook

    def compose(self) -> ComposeResult:
        yield Header()
        with Horizontal():
            yield ListView(id="notes")
            with Vertical(id="right"):
                yield RichLog(id="log", wrap=True, markup=True)
                yield Input(placeholder="Ask your notes…  (Ctrl+Q to quit)", id="ask")
        yield Footer()

    def on_mount(self) -> None:
        self._load_notes()
        self.query_one("#log", RichLog).write(
            "[dim]Ask a question about your notes below.[/dim]\n"
        )
        self.query_one("#ask", Input).focus()

    def _load_notes(self) -> None:
        notes = self.notebook.notes()
        self.sub_title = f"{len(notes)} notes"
        lv = self.query_one("#notes", ListView)
        lv.clear()
        if not notes:
            lv.append(ListItem(Label("[dim](no notes yet — add some with 'sage add')[/dim]")))
            return
        for title, chunks in notes:
            lv.append(ListItem(Label(f"{escape(title)}  [dim]{chunks}[/dim]")))

    def action_refresh_notes(self) -> None:
        self._load_notes()

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        question = event.value.strip()
        if not question:
            return
        self.query_one("#ask", Input).value = ""
        log = self.query_one("#log", RichLog)
        log.write("[b cyan]you[/b cyan] " + escape(question))
        log.write("[dim]…thinking[/dim]")

        answer = await asyncio.to_thread(self.assistant.ask, question)

        log.write("[b green]sage[/b green] " + escape(answer.text))
        if answer.sources:
            srcs = "  ".join(f"\\[{s.n}] {escape(s.title)}" for s in answer.sources)
            log.write(f"[dim]sources: {srcs}[/dim]")
        log.write("")
