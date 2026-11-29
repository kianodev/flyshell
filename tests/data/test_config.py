# tests/data/test_config.py

from flyshell import data


def test_get_config_returns_default_when_missing():
    assert data.get_config("theme", default="light") == "light"


def test_set_and_get_config_string():
    data.set_config("theme", "dark")
    assert data.get_config("theme") == "dark"


def test_set_and_get_config_json_object():
    data.set_config("settings", {"bell": False, "font_size": 12})
    assert data.get_config("settings") == {"bell": False, "font_size": 12}


def test_delete_config_removes_key():
    data.set_config("theme", "dark")
    assert data.delete_config("theme") is True
    assert data.get_config("theme") is None
