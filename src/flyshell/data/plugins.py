# src/flyshell/data/plugins.py

from flyshell.data import db_manager as db

from pathlib import Path
from typing import Any
import json
import time


def register_plugin(plugin_name: str, filename: str | Path | None = None) -> None:
    db.initialise(filename)
    now_utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    db.get_buffer(filename).register_plugin(plugin_name, now_utc)


def get_plugin_data(
    plugin_name: str, key: str, default: Any = None, filename: str | Path | None = None
) -> Any:
    db.initialise(filename)
    with db.get_connection(filename) as conn:
        row = conn.execute(
            "SELECT value FROM plugin_kv WHERE plugin_name = ? AND key = ?",
            (plugin_name, key),
        ).fetchone()
    persisted_exists = row is not None
    persisted_val = None
    if row:
        try:
            persisted_val = json.loads(row[0])
        except (ValueError, TypeError):
            persisted_val = row[0]
    return db.get_buffer(filename).resolve_plugin_data(
        plugin_name, key, persisted_exists, persisted_val, default=default
    )


def set_plugin_data(
    plugin_name: str, key: str, value: Any, filename: str | Path | None = None
) -> None:
    now_utc = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    db.get_buffer(filename).set_plugin_data(plugin_name, key, value, now_utc)


def get_all_plugin_data(plugin_name: str, filename: str | Path | None = None) -> dict:
    db.initialise(filename)
    with db.get_connection(filename) as conn:
        rows = conn.execute(
            "SELECT key, value FROM plugin_kv WHERE plugin_name = ?", (plugin_name,)
        ).fetchall()
    persisted: dict[str, Any] = {}
    for k, v in rows:
        try:
            persisted[k] = json.loads(v)
        except (ValueError, TypeError):
            persisted[k] = v
    return db.get_buffer(filename).merge_all_plugin_data(plugin_name, persisted)


def purge_plugin(plugin_name: str, filename: str | Path | None = None) -> bool:
    buf = db.get_buffer(filename)
    db.initialise(filename)
    with db.get_connection(filename) as conn:
        row = conn.execute(
            "SELECT 1 FROM plugins WHERE plugin_name = ?", (plugin_name,)
        ).fetchone()
    existed_on_disk = (
        row is not None
        and not buf._all_plugins_purged
        and plugin_name not in buf._plugins_purged
    )
    existed_in_buf = buf.purge_plugin(plugin_name)
    return existed_in_buf or existed_on_disk


def purge_all_plugin_data(filename: str | Path | None = None) -> bool:
    db.get_buffer(filename).purge_all_plugin_data()
    return True


def delete_plugin_data(
    plugin_name: str, key: str, filename: str | Path | None = None
) -> bool:
    buf = db.get_buffer(filename)
    db.initialise(filename)
    with db.get_connection(filename) as conn:
        row = conn.execute(
            "SELECT 1 FROM plugin_kv WHERE plugin_name = ? AND key = ?",
            (plugin_name, key),
        ).fetchone()
    existed_on_disk = (
        row is not None
        and not buf._all_plugins_purged
        and plugin_name not in buf._plugins_purged
        and key not in buf._plugin_kv_deletes.get(plugin_name, set())
    )
    existed_in_buf = buf.delete_plugin_data(plugin_name, key)
    return existed_in_buf or existed_on_disk
