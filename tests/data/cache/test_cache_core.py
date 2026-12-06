# tests/data/cache/test_cache_core.py

from flyshell.data import StorageBuffer

import pytest


@pytest.fixture
def buffer() -> StorageBuffer:
    return StorageBuffer()


def test_initial_buffer_is_clean(buffer):
    assert buffer.is_dirty is False
    assert buffer.pending_summary() == {
        "history": 0,
        "config": 0,
        "plugins": 0,
        "auth": 0,
        "total": 0,
    }


def test_clear_discards_all_pending_mutations_and_returns_counts(buffer):
    buffer.append_history("dir", "2026-12-01T10:00:00Z")
    buffer.set_config("theme", "dark")
    buffer.set_plugin_data("weather", "units", "metric", "2026-12-01T10:00:00Z")
    buffer.set_auth("kiano", "hash", "salt", "2026-12-01T10:00:00Z")
    assert buffer.is_dirty is True
    discarded = buffer.clear()
    assert discarded == {
        "history": 1,
        "config": 1,
        "plugins": 2,
        "auth": 1,
        "total": 5,
    }
    assert buffer.is_dirty is False
    assert buffer.pending_summary()["total"] == 0


def test_history_merge_limit_and_clear_semantics(buffer):
    persisted = [
        {"command": "cd /", "timestamp": "2026-12-01T09:00:00Z"},
        {"command": "dir", "timestamp": "2026-12-01T09:01:00Z"},
    ]
    buffer.append_history("echo hi", "2026-12-01T09:02:00Z")
    assert [e["command"] for e in buffer.merge_history(persisted)] == [
        "cd /",
        "dir",
        "echo hi",
    ]
    assert [e["command"] for e in buffer.merge_history(persisted, limit=0)] == [
        "cd /",
        "dir",
        "echo hi",
    ]
    assert [e["command"] for e in buffer.merge_history(persisted, limit=2)] == [
        "dir",
        "echo hi",
    ]
    merged = buffer.merge_history(persisted)
    merged[-1]["command"] = "mutated"
    assert buffer.merge_history(persisted)[-1]["command"] == "echo hi"

    buffer.clear_history()
    assert buffer.merge_history(persisted) == []
    buffer.append_history("fs status", "2026-12-01T09:03:00Z")
    assert [e["command"] for e in buffer.merge_history(persisted)] == ["fs status"]


def test_config_upserts_tombstones_and_deepcopy_isolation(buffer):
    nested = {"nested": [1, 2]}
    buffer.set_config("prefs", nested)
    nested["nested"].append(3)
    assert buffer.resolve_config("prefs", False, None) == {"nested": [1, 2]}
    assert (
        buffer.resolve_config("missing", False, None, default="fallback") == "fallback"
    )
    assert buffer.resolve_config("persisted_only", True, "saved") == "saved"
    assert buffer.delete_config("prefs") is True
    assert buffer.delete_config("persisted_only") is False
    assert (
        buffer.resolve_config("prefs", True, "old_disk_val", default="gone") == "gone"
    )
    assert (
        buffer.resolve_config("persisted_only", True, "saved", default="gone") == "gone"
    )
    buffer.set_config("persisted_only", "restored")
    assert buffer.resolve_config("persisted_only", True, "saved") == "restored"
