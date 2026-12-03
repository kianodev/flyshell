# tests/descriptors/test_output.py

from flyshell.descriptors import OutputStream

import io
import types
import pytest


class _DummyOutput(OutputStream):
    fd = 9
    name = "dummy_out"

    def __init__(self, default_stream, sink=None, routing="console") -> None:
        self._fallback = default_stream
        super().__init__(sink=sink, routing=routing)

    def _default_stream(self):
        return self._fallback


def test_output_stream_default_mode_is_write():
    stream = OutputStream()
    assert stream.mode == "w"


def test_output_stream_subclass_writes_to_default_stream():
    default_buf = io.StringIO()
    stream = _DummyOutput(default_buf)
    stream("hello base")
    assert default_buf.getvalue() == "hello base\n"


def test_output_stream_subclass_tee_mirrors_to_sink_and_default_stream():
    default_buf = io.StringIO()
    sink_buf = io.StringIO()
    stream = _DummyOutput(default_buf, sink=sink_buf, routing="tee")
    stream("mirrored")
    assert (default_buf.getvalue(), sink_buf.getvalue()) == ("mirrored\n", "mirrored\n")


def test_output_stream_subclass_flush_flushes_default_stream():
    flushed = []
    default_stream = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: flushed.append(True),
    )
    stream = _DummyOutput(default_stream)
    stream.flush()
    assert flushed == [True]


def test_output_stream_unimplemented_default_stream_raises_not_implemented():
    stream = OutputStream()
    with pytest.raises(NotImplementedError, match="OutputStream"):
        stream._default_stream()


def test_output_stream_call_without_sink_raises_not_implemented_on_base():
    stream = OutputStream()
    with pytest.raises(NotImplementedError, match="_default_stream"):
        stream("fail")


def test_output_stream_write_without_sink_raises_not_implemented_on_base():
    stream = OutputStream()
    with pytest.raises(NotImplementedError, match="_default_stream"):
        stream.write("fail")


def test_output_stream_flush_without_sink_raises_not_implemented_on_base():
    stream = OutputStream()
    with pytest.raises(NotImplementedError, match="_default_stream"):
        stream.flush()


def test_output_stream_isatty_without_sink_raises_not_implemented_on_base():
    stream = OutputStream()
    with pytest.raises(NotImplementedError, match="_default_stream"):
        stream.isatty()


def test_output_stream_tee_isatty_delegates_to_default_stream():
    tty_default = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: None,
        isatty=lambda: True,
    )
    stream = _DummyOutput(tty_default, sink=io.StringIO(), routing="tee")
    assert stream.isatty() is True


def test_output_stream_close_is_idempotent():
    flushed = []
    sink = types.SimpleNamespace(
        closed=False,
        write=lambda s: len(s),
        flush=lambda: flushed.append(True),
    )
    stream = _DummyOutput(io.StringIO(), sink=sink)
    stream.close()
    stream.close()
    assert (flushed, stream.closed) == ([True], True)


def test_output_stream_closed_prevents_subsequent_writes():
    stream = _DummyOutput(io.StringIO())
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'dummy_out'"):
        stream("after close")


def test_output_stream_rejects_non_string_write():
    stream = _DummyOutput(io.StringIO())
    with pytest.raises(TypeError, match="write\\(\\) argument must be str, not int"):
        stream.write(42)
