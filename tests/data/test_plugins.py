# tests/data/test_plugins.py

from flyshell import data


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
