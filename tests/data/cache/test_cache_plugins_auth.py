# tests/data/cache/test_cache_plugins_auth.py

from flyshell.data import StorageBuffer

import pytest


@pytest.fixture
def buffer() -> StorageBuffer:
    return StorageBuffer()


def test_plugin_kv_merge_tombstones_and_purge_lifecycle(buffer):
    ts = "2026-12-01T10:00:00Z"
    persisted_weather = {"units": "metric", "city": "London"}
    buffer.set_plugin_data("weather", "city", "Manchester", ts)
    buffer.delete_plugin_data("weather", "units")
    merged = buffer.merge_all_plugin_data("weather", persisted_weather)
    assert merged == {"city": "Manchester"}
    assert buffer.resolve_plugin_data("weather", "units", True, "metric", "C") == "C"
    assert (
        buffer.resolve_plugin_data("weather", "city", True, "London", "None")
        == "Manchester"
    )
    assert buffer.purge_plugin("weather") is True
    assert buffer.merge_all_plugin_data("weather", persisted_weather) == {}
    buffer.set_plugin_data("weather", "theme", "dark", ts)
    assert buffer.merge_all_plugin_data("weather", persisted_weather) == {
        "theme": "dark"
    }


def test_plugin_delete_then_set_and_deepcopy_isolation(buffer):
    ts = "2026-12-01T10:00:00Z"
    payload = {"tags": ["v1"]}
    buffer.delete_plugin_data("notes", "meta")
    buffer.set_plugin_data("notes", "meta", payload, ts)
    payload["tags"].append("mutated")

    merged = buffer.merge_all_plugin_data("notes", {"meta": {"tags": ["old"]}})
    assert merged == {"meta": {"tags": ["v1"]}}
    merged["meta"]["tags"].append("read_mutation")
    assert buffer.resolve_plugin_data("notes", "meta", False, None) == {"tags": ["v1"]}


def test_purge_all_plugins_masks_everything_until_new_writes(buffer):
    ts = "2026-12-01T10:00:00Z"
    buffer.set_plugin_data("notes", "a", 1, ts)
    buffer.purge_all_plugin_data()
    assert buffer.merge_all_plugin_data("notes", {"old": 99}) == {}
    assert buffer.merge_all_plugin_data("other", {"x": "y"}) == {}
    buffer.set_plugin_data("notes", "b", 2, ts)
    assert buffer.merge_all_plugin_data("notes", {"old": 99}) == {"b": 2}


def test_auth_buffer_lifecycle_and_transition_ordering(buffer):
    persisted = {
        "username": "kianodev",
        "hash": "old_hash",
        "salt": "old_salt",
        "created_at": "2026-10-12T00:00:00Z",
    }
    assert buffer.resolve_auth(persisted) == persisted
    buffer.set_auth("kianodev", "new_hash", "new_salt", "2026-12-01T10:00:00Z")
    assert buffer.resolve_auth(persisted)["hash"] == "new_hash"
    assert buffer.clear_auth() is True
    assert buffer.resolve_auth(persisted) is None
    assert buffer.clear_auth() is False

    buffer.set_auth(
        "restored", "restored_hash", "restored_salt", "2026-12-01T11:00:00Z"
    )
    resolved = buffer.resolve_auth(persisted)
    assert resolved is not None
    assert resolved["username"] == "restored"
