"""Offline tests for sage — core (ragstore + llmkit mock) and the Textual TUI."""

from __future__ import annotations

from llmkit import LLM

from sage.app import SageApp
from sage.core import Assistant, Notebook


def echo_llm() -> LLM:
    """A mock LLM that returns the prompt it was given (to inspect retrieval)."""
    return LLM.mock(responder=lambda messages: messages[-1].content)


# --- core ----------------------------------------------------------------
def test_notebook_add_search_and_count():
    nb = Notebook()
    nb.add_note("py.md", "Python is widely used for data science and automation.")
    nb.add_note("bread.md", "To bake bread you need flour, water, yeast and salt.")
    assert nb.count() == 2
    assert dict(nb.notes())["py.md"] == 1
    hits = nb.search("python data science")
    assert hits and hits[0].source == "py.md"


def test_assistant_feeds_notes_to_llm():
    nb = Notebook()
    nb.add_note("py.md", "Python is great for data science.")
    nb.add_note("bread.md", "Bake bread with flour and water.")
    answer = Assistant(nb, llm=echo_llm()).ask("what is python good for?")
    # echo LLM returns the prompt, so the relevant note is in the answer text.
    assert "Python" in answer.text and "bread" not in answer.text
    assert answer.sources and answer.sources[0].title == "py.md"


def test_assistant_returns_canned_answer_and_sources():
    nb = Notebook()
    nb.add_note("cats.md", "Cats are small carnivorous mammals.")
    answer = Assistant(nb, llm=LLM.mock(["Cats are mammals."])).ask("what are cats")
    assert answer.text == "Cats are mammals."
    assert len(answer.sources) == 1 and answer.sources[0].title == "cats.md"


def test_assistant_handles_no_notes():
    answer = Assistant(Notebook(), llm=echo_llm()).ask("anything?")
    assert answer.sources == [] and "no relevant notes" in answer.text


# --- TUI (Textual pilot) -------------------------------------------------
async def test_tui_submits_question_to_assistant():
    nb = Notebook()
    nb.add_note("py.md", "Python is great.")

    asked: list[str] = []

    class SpyAssistant(Assistant):
        def ask(self, question: str):
            asked.append(question)
            return super().ask(question)

    app = SageApp(SpyAssistant(nb, llm=LLM.mock(["ok"])), nb)
    async with app.run_test() as pilot:
        from textual.widgets import Input, ListView

        # Notes loaded into the sidebar.
        assert len(app.query_one("#notes", ListView).children) == 1

        app.query_one("#ask", Input).value = "what is python?"
        await pilot.press("enter")
        await pilot.pause()

    assert asked == ["what is python?"]
