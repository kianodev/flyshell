# tests/data/test_plugins.py

from flyshell import constants as c
from flyshell import data

import sqlite3


def test_set_and_get_plugin_data():
    data.set_plugin_data("notes", "font", "monospace")
    data.set_plugin_data("notes", "count", 42)
    assert data.get_plugin_data("notes", "font") == "monospace"
    assert data.get_plugin_data("notes", "count") == 42


def test_get_all_plugin_data():
    data.set_plugin_data("notes", "font", "monospace")
    data.set_plugin_data("notes", "count", 42)
    assert data.get_all_plugin_data("notes") == {"font": "monospace", "count": 42}


def test_purge_plugin_cascades_and_isolates_other_plugins():
    data.set_plugin_data("notes", "font", "monospace")
    data.set_plugin_data("scratchpad", "draft", "hello world")
    assert data.purge_plugin("notes") is True
    assert data.get_all_plugin_data("notes") == {}
    assert data.get_plugin_data("scratchpad", "draft") == "hello world"


def test_delete_plugin_data_and_purge_all_plugin_data():
    data.set_plugin_data("notes", "a", 1)
    data.set_plugin_data("notes", "b", 2)
    data.set_plugin_data("weather", "unit", "C")
    assert data.delete_plugin_data("notes", "a") is True
    assert data.delete_plugin_data("notes", "nonexistent") is False
    assert data.get_all_plugin_data("notes") == {"b": 2}
    assert data.purge_all_plugin_data() is True
    assert data.get_all_plugin_data("notes") == {}
    assert data.get_all_plugin_data("weather") == {}


def test_get_plugin_data_falls_back_to_raw_string_on_invalid_json():
    data.register_plugin("rawplug")
    with sqlite3.connect(c.FILE_PATH) as conn:
        with conn:
            conn.execute(
                "INSERT INTO plugin_kv (plugin_name, key, value) VALUES (?, ?, ?)",
                ("rawplug", "bad_json", "{broken"),
            )
    assert data.get_plugin_data("rawplug", "bad_json") == "{broken"
