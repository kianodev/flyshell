# tests/descriptors/output/test_output_lifecycle.py

from flyshell.descriptors import Stderr, Stdout

import io
import sys
import types
import pytest


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_close_flushes_open_sink_once_and_is_idempotent(stream_cls):
    flushed = []
    sink = types.SimpleNamespace(
        closed=False,
        write=lambda s: len(s),
        flush=lambda: flushed.append(True),
    )
    stream = stream_cls(sink)
    stream.close()
    stream.close()
    assert (flushed, stream.closed) == ([True], True)


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_close_skips_flush_when_sink_already_closed(stream_cls):
    buf = io.StringIO()
    stream = stream_cls(buf)
    buf.close()
    stream.close()
    assert stream.closed is True


@pytest.mark.parametrize(
    ("stream_cls", "sys_attr"),
    [(Stdout, "stdout"), (Stderr, "stderr")],
)
def test_output_stream_close_does_not_close_system_stream(stream_cls, sys_attr):
    stream = stream_cls()
    stream.close()
    assert getattr(sys, sys_attr).closed is False


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_closed_isatty_returns_false(stream_cls):
    tty_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: None,
        isatty=lambda: True,
    )
    stream = stream_cls(tty_sink)
    stream.close()
    assert stream.isatty() is False


@pytest.mark.parametrize(
    ("stream_cls", "expected_name"),
    [(Stdout, "stdout"), (Stderr, "stderr")],
)
def test_output_stream_closed_raises_value_error_on_all_operations(
    stream_cls, expected_name
):
    stream = stream_cls(io.StringIO())
    stream.close()
    pattern = f"closed descriptor '{expected_name}'"

    with pytest.raises(ValueError, match=pattern):
        stream("fail")
    with pytest.raises(ValueError, match=pattern):
        stream.write("fail")
    with pytest.raises(ValueError, match=pattern):
        stream.writelines(["fail\n"])
    with pytest.raises(ValueError, match=pattern):
        stream.flush()
    with pytest.raises(ValueError, match=pattern):
        stream.bind(None)
    with pytest.raises(ValueError, match=pattern):
        stream.set_routing("silent")
