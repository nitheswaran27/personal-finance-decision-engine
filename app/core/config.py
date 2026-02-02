from __future__ import annotations

import os
from pathlib import Path


def get_db_path() -> Path:
    return Path(os.getenv("AUDIT_DB_PATH", "audit.db"))
