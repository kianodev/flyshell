# tests/abstract/base_plugin/test_base_plugin_stdout_hook.py

from flyshell import BasePlugin, reset_ctx
from flyshell.descriptors import stdout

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
    assert plugin.stdout is stdout
    assert plugin.stdout.fd == 1
    assert plugin.stdout.name == "stdout"
    assert plugin.stdout.closed is False


def test_read_only_property(plugin: DummyPlugin):
    with pytest.raises(AttributeError):
        plugin.stdout = None


def test_call_capture_mode_with_sep_end(plugin: DummyPlugin):
    buf = io.StringIO()
    plugin.stdout.bind(buf, routing="capture")
    plugin.stdout("a", "b", "c", sep="-", end="!\n")
    assert buf.getvalue() == "a-b-c!\n"


def test_write_writelines_flush(plugin: DummyPlugin):
    buf = io.StringIO()
    plugin.stdout.bind(buf, routing="capture")
    written = plugin.stdout.write("hello ")
    assert written == 6
    plugin.stdout.writelines(["world", "!\n"])
    plugin.stdout.flush()
    assert buf.getvalue() == "hello world!\n"


def test_write_non_str_raises_type_error(plugin: DummyPlugin):
    buf = io.StringIO()
    plugin.stdout.bind(buf, routing="capture")
    with pytest.raises(TypeError, match="must be str"):
        plugin.stdout.write(123)


def test_silent_mode_discards_output(plugin: DummyPlugin):
    buf = io.StringIO()
    plugin.stdout.bind(buf, routing="silent")
    plugin.stdout("should not appear")
    assert buf.getvalue() == ""
    assert plugin.stdout.isatty() is False


def test_tee_mode_writes_to_sink_and_default(plugin: DummyPlugin, capsys):
    buf = io.StringIO()
    plugin.stdout.bind(buf, routing="tee")
    plugin.stdout("both places", flush=True)
    captured = capsys.readouterr()
    assert buf.getvalue() == "both places\n"
    assert captured.out == "both places\n"


def test_invalid_routing_raises(plugin: DummyPlugin):
    with pytest.raises(ValueError, match="Invalid output routing mode"):
        plugin.stdout.set_routing("invalid")


def test_capture_without_sink_raises(plugin: DummyPlugin):
    with pytest.raises(ValueError, match="requires a bound sink"):
        plugin.stdout.set_routing("capture")


def test_closed_descriptor_raises(plugin: DummyPlugin):
    plugin.stdout.close()
    with pytest.raises(ValueError, match="closed descriptor"):
        plugin.stdout("nope")
