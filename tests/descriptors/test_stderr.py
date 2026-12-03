# tests/descriptors/test_stderr.py

from flyshell.descriptors import Stderr, stderr, stdout

import io
import sys
import types
import pytest


def test_stderr_metadata_defaults():
    stream = Stderr()
    assert (stream.fd, stream.name, stream.mode) == (2, "stderr", "w")


def test_stderr_default_call_writes_to_sys_stderr(capsys):
    stream = Stderr()
    stream("something went wrong")
    captured = capsys.readouterr()
    assert (captured.out, captured.err) == ("", "something went wrong\n")


def test_stderr_default_call_auto_flushes_target():
    flushed = []
    fake_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: flushed.append(True),
    )
    stream = Stderr(fake_sink)
    stream("immediate")
    assert flushed == [True]


def test_stderr_capture_routing_writes_only_to_bound_sink(capsys):
    buf = io.StringIO()
    stream = Stderr(buf, routing="capture")
    stream("captured error")
    assert (buf.getvalue(), capsys.readouterr().err) == ("captured error\n", "")


def test_stderr_silent_routing_suppresses_sys_stderr(capsys):
    stream = Stderr(routing="silent")
    stream("suppressed error")
    assert capsys.readouterr().err == ""


def test_stderr_tee_routing_mirrors_to_sink_and_sys_stderr(capsys):
    buf = io.StringIO()
    stream = Stderr(buf, routing="tee")
    stream("mirrored error")
    assert (buf.getvalue(), capsys.readouterr().err) == (
        "mirrored error\n",
        "mirrored error\n",
    )


def test_stderr_remains_independent_from_stdout_routing(capsys):
    out_buf = io.StringIO()
    stdout.bind(out_buf, routing="capture")
    stderr("visible error")
    assert (out_buf.getvalue(), capsys.readouterr().err) == ("", "visible error\n")


def test_stderr_proxy_delegates_to_active_context():
    buf = io.StringIO()
    stderr.bind(buf)
    stderr("via proxy")
    assert buf.getvalue() == "via proxy\n"


def test_stderr_call_with_flush_false_skips_target_flush():
    flushed = []
    fake_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: flushed.append(True),
    )
    stream = Stderr(fake_sink)
    stream("deferred", flush=False)
    assert flushed == []


def test_stderr_call_with_no_arguments_writes_only_newline():
    buf = io.StringIO()
    stream = Stderr(buf)
    stream()
    assert buf.getvalue() == "\n"


def test_stderr_stringio_sink_isatty_is_false():
    stream = Stderr(io.StringIO())
    assert stream.isatty() is False


def test_stderr_closed_isatty_returns_false():
    tty_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: None,
        isatty=lambda: True,
    )
    stream = Stderr(tty_sink)
    stream.close()
    assert stream.isatty() is False


def test_stderr_set_routing_rejects_unknown_mode():
    stream = Stderr()
    with pytest.raises(ValueError, match="Invalid output routing mode 'invalid'"):
        stream.set_routing("invalid")


def test_stderr_capture_routing_without_sink_raises_value_error():
    stream = Stderr()
    with pytest.raises(
        ValueError, match="Routing mode 'capture' requires a bound sink"
    ):
        stream.set_routing("capture")


def test_stderr_tee_routing_without_sink_raises_value_error():
    stream = Stderr()
    with pytest.raises(ValueError, match="Routing mode 'tee' requires a bound sink"):
        stream.set_routing("tee")


def test_stderr_tee_flush_flushes_both_sink_and_sys_stderr(monkeypatch):
    events = []
    fake_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: events.append("sink"),
    )
    monkeypatch.setattr(sys.stderr, "flush", lambda: events.append("sys"))
    stream = Stderr(fake_sink, routing="tee")
    stream.flush()
    assert events == ["sink", "sys"]


def test_stderr_tee_isatty_reflects_sys_stderr_not_buffer(monkeypatch):
    monkeypatch.setattr(sys.stderr, "isatty", lambda: True)
    stream = Stderr(io.StringIO(), routing="tee")
    assert stream.isatty() is True


def test_stderr_bind_none_resets_capture_routing_back_to_console():
    stream = Stderr(io.StringIO(), routing="capture")
    stream.bind(None)
    assert stream.routing == "console"


def test_stderr_write_rejects_non_string_with_type_error():
    stream = Stderr(io.StringIO())
    with pytest.raises(TypeError, match="write\\(\\) argument must be str, not bytes"):
        stream.write(b"err bytes")


def test_stderr_close_does_not_close_sys_stderr():
    stream = Stderr()
    stream.close()
    assert sys.stderr.closed is False


def test_stderr_closed_raises_on_call():
    stream = Stderr(io.StringIO())
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stderr'"):
        stream("fail")


def test_stderr_closed_raises_on_write():
    stream = Stderr(io.StringIO())
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stderr'"):
        stream.write("fail")


def test_stderr_closed_raises_on_flush():
    stream = Stderr(io.StringIO())
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stderr'"):
        stream.flush()


def test_stderr_closed_raises_on_bind():
    stream = Stderr(io.StringIO())
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stderr'"):
        stream.bind(None)


def test_stderr_proxy_repr_includes_fd_and_target():
    assert "fd=2" in repr(stderr)
