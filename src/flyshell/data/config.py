# src/flyshell/data/config.py

from flyshell.data import db_manager as db

from pathlib import Path
from typing import Any
import json


def get_config(
    key: str, default: Any = None, filename: str | Path | None = None
) -> Any:
    db.initialise(filename)
    with db.get_connection(filename) as conn:
        row = conn.execute(
            "SELECT value FROM core_config WHERE key = ?", (key,)
        ).fetchone()
    persisted_exists = row is not None
    persisted_val = None
    if row:
        try:
            persisted_val = json.loads(row[0])
        except (ValueError, TypeError):
            persisted_val = row[0]
    return db.get_buffer(filename).resolve_config(
        key, persisted_exists, persisted_val, default=default
    )


def set_config(key: str, value: Any, filename: str | Path | None = None) -> None:
    db.get_buffer(filename).set_config(key, value)


def delete_config(key: str, filename: str | Path | None = None) -> bool:
    buf = db.get_buffer(filename)
    db.initialise(filename)
    with db.get_connection(filename) as conn:
        row = conn.execute("SELECT 1 FROM core_config WHERE key = ?", (key,)).fetchone()
    existed_on_disk = row is not None and key not in buf._config_deletes
    existed_in_buf = buf.delete_config(key)
    return existed_in_buf or existed_on_disk
