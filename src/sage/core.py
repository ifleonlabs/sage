"""The non-UI core: a Notebook (over ragstore) and an Assistant (over llmkit).

Keeping this UI-free means the TUI, the CLI, and the tests all share one tested
implementation. The Assistant answers from retrieved notes and runs offline
(llmkit's mock) when there's no API key.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from llmkit import LLM, PromptTemplate
from ragstore import Hit, RagStore

SYSTEM = (
    "You are sage, a concise assistant. Answer the user's question using ONLY the "
    "provided notes. If the notes don't contain the answer, say so plainly. "
    "Cite the notes you use with their [n] markers."
)
TEMPLATE = "Notes:\n{context}\n\nQuestion: {question}\n\nAnswer (cite as [n]):"


@dataclass
class Source:
    n: int
    title: str
    snippet: str


@dataclass
class Answer:
    text: str
    sources: list[Source] = field(default_factory=list)


class Notebook:
    """Your notes, indexed for retrieval by ragstore."""

    def __init__(self, path: str | Path | None = None, *, top_k: int = 4,
                 method: str = "bm25") -> None:
        self.store = RagStore(path)
        self.top_k = top_k
        self.method = method

    def add_note(self, title: str, text: str) -> int:
        return self.store.add_document(title, text)

    def add_file(self, path: str | Path) -> tuple[str, int]:
        p = Path(path)
        return p.name, self.add_note(p.name, p.read_text(encoding="utf-8"))

    def notes(self) -> list[tuple[str, int]]:
        return self.store.documents()

    def search(self, query: str, k: int | None = None) -> list[Hit]:
        return self.store.search(query, k or self.top_k, method=self.method)

    def count(self) -> int:
        return self.store.chunk_count()

    def reset(self) -> None:
        self.store.reset()


class Assistant:
    def __init__(self, notebook: Notebook, *, llm: LLM | None = None,
                 model: str = "opus") -> None:
        self.notebook = notebook
        self._llm = llm
        self._model = model
        self._template = PromptTemplate(TEMPLATE)

    @property
    def llm(self) -> LLM:
        if self._llm is None:
            self._llm = LLM.from_env(model=self._model, system=SYSTEM)
        return self._llm

    def ask(self, question: str) -> Answer:
        hits = self.notebook.search(question)
        context = (
            "\n\n".join(f"[{i + 1}] ({h.source}) {h.text}" for i, h in enumerate(hits))
            if hits else "(no relevant notes found)"
        )
        text = str(self.llm.ask(self._template.render(context=context, question=question)))
        sources = [
            Source(n=i + 1, title=h.source, snippet=h.text[:120].strip())
            for i, h in enumerate(hits)
        ]
        return Answer(text=text, sources=sources)
