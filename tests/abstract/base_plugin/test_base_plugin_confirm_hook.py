# tests/abstract/base_plugin/test_base_plugin_confirm_hook.py

from flyshell import BasePlugin, reset_ctx
from flyshell.descriptors import confirm

import pytest


class DummyPlugin(BasePlugin):
    name = "Dummy Plugin"
    identifier = "dummy"

    def execute(self, args: list) -> int:
        return 0


@pytest.fixture
def plugin() -> DummyPlugin:
    reset_ctx()
    return DummyPlugin({"plugin_name": "dummy", "storage": {}, "api_keys": {}})


def test_exposes_active_proxy(plugin: DummyPlugin):
    assert plugin.confirm is confirm
    assert plugin.confirm.fd == 3
    assert plugin.confirm.name == "confirm"
    assert plugin.confirm.closed is False


def test_read_only_property(plugin: DummyPlugin):
    with pytest.raises(AttributeError):
        plugin.confirm = None


def test_force_bypasses_non_tty(plugin: DummyPlugin):
    plugin.confirm.bind("")
    assert plugin.confirm("Delete?", force=True) is True


def test_non_tty_without_force_raises(plugin: DummyPlugin):
    plugin.confirm.bind("y\n")
    with pytest.raises(RuntimeError, match="Interactive confirmation unavailable"):
        plugin.confirm("Delete?")


@pytest.mark.parametrize(
    "answer,default,strict,expected",
    [
        ("y", False, False, True),
        ("yes", False, False, True),
        ("Y", False, False, True),
        ("n", True, False, False),
        ("no", True, False, False),
        ("", True, False, True),
        ("", False, False, False),
        ("maybe", True, False, False),
    ],
)
def test_responses_and_defaults(
    plugin: DummyPlugin,
    monkeypatch,
    answer: str,
    default: bool | None,
    strict: bool,
    expected: bool,
):
    plugin.confirm.bind(f"{answer}\n")
    monkeypatch.setattr(plugin.confirm.descriptor, "isatty", lambda: True)
    assert plugin.confirm("Proceed", default=default, strict=strict) is expected


def test_strict_retries_until_valid(plugin: DummyPlugin, monkeypatch):
    plugin.confirm.bind("invalid\nmaybe\nyes\n")
    monkeypatch.setattr(plugin.confirm.descriptor, "isatty", lambda: True)
    assert plugin.confirm("Proceed", default=None, strict=True) is True


def test_eof_returns_false(plugin: DummyPlugin, monkeypatch):
    plugin.confirm.bind("")
    monkeypatch.setattr(plugin.confirm.descriptor, "isatty", lambda: True)
    assert plugin.confirm("Proceed") is False


def test_closed_descriptor_raises(plugin: DummyPlugin):
    plugin.confirm.close()
    with pytest.raises(ValueError, match="closed descriptor"):
        plugin.confirm("Proceed", force=True)
