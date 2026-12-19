# tests/abstract/base_plugin/test_base_plugin_stdin_hook.py

from flyshell import BasePlugin, reset_ctx
from flyshell.descriptors import stdin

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
    assert plugin.stdin is stdin
    assert plugin.stdin.fd == 0
    assert plugin.stdin.name == "stdin"
    assert plugin.stdin.closed is False


def test_read_only_property(plugin: DummyPlugin):
    with pytest.raises(AttributeError):
        plugin.stdin = None


def test_call_reads_buffered_line(plugin: DummyPlugin):
    plugin.stdin.bind("hello world\nsecond line\n")
    assert plugin.stdin() == "hello world"
    assert plugin.stdin("prompt: ") == "second line"


def test_call_raises_eof_when_exhausted(plugin: DummyPlugin):
    plugin.stdin.bind("")
    with pytest.raises(EOFError):
        plugin.stdin()


def test_readline_and_read(plugin: DummyPlugin):
    plugin.stdin.bind("line1\nline2\nline3")
    assert plugin.stdin.readline() == "line1\n"
    assert plugin.stdin.read(5) == "line2"
    assert plugin.stdin.read() == "\nline3"


def test_isatty_with_buffer_vs_default(plugin: DummyPlugin):
    assert plugin.stdin.isatty() is True
    plugin.stdin.bind("abc")
    assert plugin.stdin.isatty() is False


def test_closed_descriptor_raises(plugin: DummyPlugin):
    plugin.stdin.close()
    assert plugin.stdin.closed is True
    with pytest.raises(ValueError, match="closed descriptor"):
        plugin.stdin()
