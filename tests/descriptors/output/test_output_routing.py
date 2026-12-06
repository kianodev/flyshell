# tests/descriptors/output/test_output_routing.py

from flyshell.descriptors import Stderr, Stdout

import io
import sys
import types
import pytest


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_default_routing_is_console(stream_cls):
    stream = stream_cls()
    assert stream.routing == "console"


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_bind_with_routing_switches_sink_and_mode_atomically(stream_cls):
    buf = io.StringIO()
    stream = stream_cls()
    stream.bind(buf, routing="capture")
    assert (stream.routing, stream.isatty()) == ("capture", False)


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_bind_none_resets_capture_routing_back_to_console(stream_cls):
    stream = stream_cls(io.StringIO(), routing="capture")
    stream.bind(None)
    assert stream.routing == "console"


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_set_routing_rejects_unknown_mode(stream_cls):
    stream = stream_cls()
    with pytest.raises(ValueError, match="Invalid output routing mode 'crap'"):
        stream.set_routing("crap")


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
@pytest.mark.parametrize("mode", ["capture", "tee"])
def test_output_stream_capture_and_tee_without_sink_raise_value_error(stream_cls, mode):
    stream = stream_cls()
    with pytest.raises(
        ValueError, match=f"Routing mode '{mode}' requires a bound sink"
    ):
        stream.set_routing(mode)
    with pytest.raises(
        ValueError, match=f"Routing mode '{mode}' requires a bound sink"
    ):
        stream_cls(routing=mode)


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_silent_routing_suppresses_sink_and_flush_but_counts_chars(
    stream_cls,
):
    flushed = []
    buf = io.StringIO()
    fake_sink = types.SimpleNamespace(
        write=buf.write,
        flush=lambda: flushed.append(True),
        isatty=lambda: True,
    )
    stream = stream_cls(fake_sink, routing="silent")
    assert stream.write("payload") == 7
    stream("ignored")
    stream.flush()
    assert (buf.getvalue(), flushed, stream.isatty()) == ("", [], False)


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_isatty_delegates_correctly_across_modes(stream_cls):
    tty_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: None,
        isatty=lambda: True,
    )
    bare_sink = types.SimpleNamespace(write=lambda s: len(s), flush=lambda: None)

    assert stream_cls(tty_sink).isatty() is True
    assert stream_cls(io.StringIO()).isatty() is False
    assert stream_cls(bare_sink).isatty() is False
    assert stream_cls(tty_sink, routing="capture").isatty() is False


@pytest.mark.parametrize(
    ("stream_cls", "sys_attr"),
    [(Stdout, "stdout"), (Stderr, "stderr")],
)
def test_output_stream_tee_flushes_both_and_reflects_default_isatty(
    monkeypatch, stream_cls, sys_attr
):
    events = []
    fake_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: events.append("sink"),
    )
    sys_stream = getattr(sys, sys_attr)
    monkeypatch.setattr(sys_stream, "flush", lambda: events.append("sys"))
    monkeypatch.setattr(sys_stream, "isatty", lambda: True)

    stream = stream_cls(fake_sink, routing="tee")
    assert stream.isatty() is True
    stream.flush()
    assert events == ["sink", "sys"]
