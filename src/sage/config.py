"""Settings for sage."""

from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass
class Settings:
    db_path: str = "sage.db"
    model: str = "opus"      # llmkit alias or full model id
    top_k: int = 4

    @classmethod
    def from_env(cls) -> "Settings":
        return cls(
            db_path=os.environ.get("SAGE_DB", cls.db_path),
            model=os.environ.get("SAGE_MODEL", cls.model),
        )
