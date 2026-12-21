# tests/abstract/base_plugin/test_base_plugin_stderr_hook.py

from flyshell import BasePlugin, reset_ctx
from flyshell.descriptors import stderr

import io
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
    assert plugin.stderr is stderr
    assert plugin.stderr.fd == 2
    assert plugin.stderr.name == "stderr"
    assert plugin.stderr.closed is False


def test_read_only_property(plugin: DummyPlugin):
    with pytest.raises(AttributeError):
        plugin.stderr = None


def test_call_capture_plain(plugin: DummyPlugin):
    buf = io.StringIO()
    plugin.stderr.bind(buf, routing="capture")
    plugin.stderr("boom", flush=True)
    assert buf.getvalue() == "boom\n"


@pytest.mark.parametrize("level", ["warn", "err", "criterr"])
def test_levels_non_tty_strip_prefix(plugin: DummyPlugin, level: str):
    buf = io.StringIO()
    plugin.stderr.bind(buf, routing="capture")
    assert plugin.stderr.isatty() is False
    getattr(plugin.stderr, level)("something happened")
    assert buf.getvalue() == "something happened\n"


@pytest.mark.parametrize(
    "level,expected_prefix",
    [
        ("warn", "\n⚠️ Warning: "),
        ("err", "\nError: "),
        ("criterr", "\n❌ CRITICAL ERROR: "),
    ],
)
def test_levels_tty_include_prefix(
    plugin: DummyPlugin, monkeypatch, level: str, expected_prefix: str
):
    buf = io.StringIO()
    plugin.stderr.bind(buf, routing="capture")
    monkeypatch.setattr(plugin.stderr.descriptor, "isatty", lambda: True)
    getattr(plugin.stderr, level)("msg")
    assert buf.getvalue() == f"{expected_prefix}msg\n"


def test_invalid_level_raises(plugin: DummyPlugin):
    buf = io.StringIO()
    plugin.stderr.bind(buf, routing="capture")
    with pytest.raises(ValueError, match="Invalid error severity level"):
        plugin.stderr("oops", level="fatal")


def test_write_and_silent_mode(plugin: DummyPlugin):
    buf = io.StringIO()
    plugin.stderr.bind(buf, routing="silent")
    plugin.stderr.err("hidden")
    assert buf.getvalue() == ""


def test_closed_descriptor_raises(plugin: DummyPlugin):
    plugin.stderr.close()
    with pytest.raises(ValueError, match="closed descriptor"):
        plugin.stderr.err("nope")
