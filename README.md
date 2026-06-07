# sage

A **terminal second brain**. Keep notes, search them, and ask an AI that answers **from your notes** — all in a TUI. Built on two engine parts: **[ragstore](https://github.com/ifleonlabs/ragstore)** for retrieval (BM25) and **[llmkit](https://github.com/ifleonlabs/llmkit)** for the answers.

This is **project #18** in a series and a deliberate change of modality — everything before it was a library, a CLI, or a FastAPI+React web app. sage is a **[Textual](https://textual.textualize.io/) TUI**, and a small capstone that composes the AI engine parts. It runs offline (llmkit's mock) so you can try the whole flow with no API key.

## Install

```bash
git clone https://github.com/ifleonlabs/sage.git
cd sage
uv sync
```

## Use it

```bash
sage add notes/*.md            # add notes to your brain
sage tui                       # launch the terminal UI
```

In the TUI: your notes are listed on the left; type a question at the bottom and sage retrieves the most relevant notes and answers, citing them. `Ctrl+Q` quits, `Ctrl+R` refreshes the list.

Prefer one-shot from the shell?

```bash
sage ask "what does the handbook say about refunds?"
sage notes                     # list notes
sage reset                     # clear the brain
```

Without `ANTHROPIC_API_KEY`, sage answers via llmkit's offline mock (handy for trying the flow). Set the key for real Claude answers; pick a model with `SAGE_MODEL=sonnet`.

## How it fits together

```
   notes ──▶ ragstore (chunk + BM25 index)
                 │  retrieve top-k for the question
                 ▼
   question ──▶ llmkit (answer from the retrieved notes, with citations)
                 │
                 ▼
   Textual TUI (notes sidebar · answer log · ask box)
```

The non-UI logic (`sage.core`: `Notebook` + `Assistant`) is shared by the TUI, the CLI, and the tests — so it's all one tested implementation.

## As a library

```python
from sage import Notebook, Assistant

nb = Notebook("sage.db")
nb.add_note("handbook.md", text)

answer = Assistant(nb).ask("How do refunds work?")
print(answer.text)
for s in answer.sources:
    print(f"[{s.n}] {s.title}")
```

## Development

```bash
uv sync
uv run pytest        # offline — core via the llmkit mock, the TUI via Textual's pilot
```

The TUI itself is tested headlessly: `App.run_test()` drives it like a user (type a question, press Enter) and asserts the wiring.

## Project layout

```
sage/
├── pyproject.toml          # depends on ragstore + llmkit (from GitHub)
├── main.py
├── src/sage/
│   ├── core.py             # Notebook (ragstore) + Assistant (llmkit)
│   ├── app.py              # the Textual TUI
│   ├── cli.py              # add / ask / notes / reset / tui
│   └── config.py
└── tests/
```

## License

MIT
