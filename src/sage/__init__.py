"""sage — a terminal second brain: notes + retrieval (ragstore) + AI answers
(llmkit), in a Textual TUI."""

from .core import Answer, Assistant, Notebook, Source

__version__ = "0.1.0"

__all__ = ["Notebook", "Assistant", "Answer", "Source"]
