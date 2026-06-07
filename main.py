"""Convenience entry point so you can run sage without installing.

    python main.py add notes.md
    python main.py tui
"""

from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "src"))

from sage.cli import app  # noqa: E402

if __name__ == "__main__":
    app()
