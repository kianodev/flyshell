# src/flyshell/data/db_manager.py

from flyshell import get_ctx
from flyshell.data.cache import StorageBuffer

from pathlib import Path
import sqlite3


def _resolve_target(filename: str | Path | None = None) -> Path:
    if filename is not None:
        return Path(filename)
    file_path = get_ctx().file_path
    assert file_path is not None
    return file_path


def get_buffer(filename: str | Path | None = None) -> StorageBuffer:
    buffers = get_ctx().db_buffers
    key = str(_resolve_target(filename))
    buf = buffers.get(key)
    if buf is None:
        buf = StorageBuffer()
        buffers[key] = buf
    return buf


def get_cache_summary(filename: str | Path | None = None) -> dict[str, int]:
    return get_buffer(filename).pending_summary()


def dump_cache(filename: str | Path | None = None) -> dict[str, int]:
    target = _resolve_target(filename)
    buf = get_buffer(target)
    if not buf.is_dirty:
        return buf.pending_summary()
    initialise(target)
    with get_connection(target) as conn:
        return buf.dump(conn)


def dump_all_caches() -> dict[str, int]:
    totals = {"history": 0, "config": 0, "plugins": 0, "auth": 0, "total": 0}
    for key, buf in list(get_ctx().db_buffers.items()):
        if not buf.is_dirty:
            continue
        initialise(key)
        with get_connection(key) as conn:
            flushed = buf.dump(conn)
        for k in totals:
            totals[k] += flushed[k]
    return totals


def clear_cache(filename: str | Path | None = None) -> dict[str, int]:
    return get_buffer(filename).clear()


def clear_all_caches() -> None:
    buffers = get_ctx().db_buffers
    for buf in buffers.values():
        buf.reset_state()
    buffers.clear()


def get_storage_size(filename: str | Path | None = None) -> str:
    target = _resolve_target(filename)
    if not target.exists():
        return "File not found"
    num_bytes = float(target.stat().st_size)
    for unit in ["B", "KB", "MB", "GB"]:
        if num_bytes < 1024.0:
            return (
                f"{int(num_bytes)} {unit}" if unit == "B" else f"{num_bytes:.2f} {unit}"
            )
        num_bytes /= 1024.0
    return f"{num_bytes:.2f} TB"


def get_connection(filename: str | Path | None = None) -> sqlite3.Connection:
    target = _resolve_target(filename)
    if str(target) != ":memory:":
        target.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(target)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def initialise(
    filename: str | Path | None = None, initialised: set[str] | None = None
) -> None:
    target = _resolve_target(filename)
    if initialised is None:
        initialised = get_ctx().initialised_dbs
    target_key = str(target)
    if target_key in initialised:
        return
    with get_connection(filename) as conn:
        conn.execute("PRAGMA foreign_keys = ON;")
        current_version = conn.execute("PRAGMA user_version;").fetchone()[0]
        if current_version == 0:
            with conn:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS auth (
                        id INTEGER PRIMARY KEY CHECK (id = 1),
                        username TEXT NOT NULL,
                        hash TEXT NOT NULL,
                        salt TEXT NOT NULL,
                        created_at TEXT NOT NULL
                    );
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS cmd_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        command TEXT NOT NULL,
                        timestamp TEXT NOT NULL
                    );
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS core_config (
                        key TEXT PRIMARY KEY,
                        value TEXT NOT NULL
                    );
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS plugins (
                        plugin_name TEXT PRIMARY KEY,
                        installed_at TEXT NOT NULL,
                        is_enabled INTEGER NOT NULL DEFAULT 1
                    );
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS plugin_kv (
                        plugin_name TEXT NOT NULL,
                        key TEXT NOT NULL,
                        value TEXT NOT NULL,
                        PRIMARY KEY (plugin_name, key),
                        FOREIGN KEY (plugin_name) REFERENCES plugins(plugin_name) ON DELETE CASCADE
                    );
                """)
                conn.execute("PRAGMA user_version = 1;")
    initialised.add(target_key)
