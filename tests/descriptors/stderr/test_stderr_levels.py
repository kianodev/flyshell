# tests/descriptors/stderr/test_stderr_levels.py

from flyshell.descriptors import Stderr

import io
import sys
import types
import pytest


def _make_tty_sink() -> tuple[io.StringIO, types.SimpleNamespace]:
    buf = io.StringIO()
    sink = types.SimpleNamespace(
        write=buf.write,
        flush=buf.flush,
        isatty=lambda: True,
    )
    return buf, sink


def test_stderr_warn_prefixes_warning_badge_when_tty():
    buf, sink = _make_tty_sink()
    stream = Stderr(sink)
    stream.warn("deprecated flag")
    assert buf.getvalue() == "\n⚠️ Warning: deprecated flag\n"


def test_stderr_err_prefixes_error_label_when_tty():
    buf, sink = _make_tty_sink()
    stream = Stderr(sink)
    stream.err("file not found")
    assert buf.getvalue() == "\nError: file not found\n"


def test_stderr_criterr_prefixes_critical_badge_when_tty():
    buf, sink = _make_tty_sink()
    stream = Stderr(sink)
    stream.criterr("database corrupted")
    assert buf.getvalue() == "\n❌ CRITICAL ERROR: database corrupted\n"


def test_stderr_call_with_explicit_level_kwarg_formats_when_tty():
    buf, sink = _make_tty_sink()
    stream = Stderr(sink)
    stream("disk low", level="warn")
    assert buf.getvalue() == "\n⚠️ Warning: disk low\n"


def test_stderr_severity_helpers_join_multiple_values_with_sep():
    buf, sink = _make_tty_sink()
    stream = Stderr(sink)
    stream.err("code", 404, sep=": ", end="!\n")
    assert buf.getvalue() == "\nError: code: 404!\n"


def test_stderr_tee_mode_applies_severity_prefix_when_sys_stderr_is_tty(
    monkeypatch, capsys
):
    monkeypatch.setattr(sys.stderr, "isatty", lambda: True)
    buf = io.StringIO()
    stream = Stderr(buf, routing="tee")
    stream.warn("mirrored warning")
    assert (buf.getvalue(), capsys.readouterr().err) == (
        "\n⚠️ Warning: mirrored warning\n",
        "\n⚠️ Warning: mirrored warning\n",
    )


def test_stderr_severity_helpers_omit_prefix_when_not_tty():
    buf = io.StringIO()
    stream = Stderr(buf)
    stream.warn("raw warning")
    stream.err("raw error")
    stream.criterr("raw critical")
    assert buf.getvalue() == "raw warning\nraw error\nraw critical\n"


def test_stderr_capture_mode_omits_prefix_even_when_sink_is_tty():
    buf, sink = _make_tty_sink()
    stream = Stderr(sink, routing="capture")
    stream.criterr("captured critical")
    assert buf.getvalue() == "captured critical\n"


def test_stderr_silent_mode_suppresses_severity_helpers():
    buf, sink = _make_tty_sink()
    stream = Stderr(sink, routing="silent")
    stream.warn("w")
    stream.err("e")
    stream.criterr("c")
    assert buf.getvalue() == ""


def test_stderr_call_rejects_unknown_level_value():
    stream = Stderr(io.StringIO())
    with pytest.raises(ValueError, match="Invalid error severity level 'fatal'"):
        stream("boom", level="fatal")
    with pytest.raises(ValueError, match="Invalid error severity level 'info'"):
        stream("note", level="info")


def test_stderr_severity_helpers_handle_empty_and_multiline_payloads():
    buf, sink = _make_tty_sink()
    stream = Stderr(sink)
    stream.warn("")
    stream.err()
    stream.criterr("line 1\nline 2 café")
    assert buf.getvalue() == (
        "\n⚠️ Warning: \n" "\nError: \n" "\n❌ CRITICAL ERROR: line 1\nline 2 café\n"
    )


def test_stderr_warn_with_flush_false_defers_flush():
    flushed = []
    sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: flushed.append(True),
        isatty=lambda: True,
    )
    stream = Stderr(sink)
    stream.warn("deferred", flush=False)
    assert flushed == []


def test_stderr_severity_helpers_raise_when_closed():
    stream = Stderr(io.StringIO())
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stderr'"):
        stream.warn("fail")
    with pytest.raises(ValueError, match="closed descriptor 'stderr'"):
        stream.err("fail")
    with pytest.raises(ValueError, match="closed descriptor 'stderr'"):
        stream.criterr("fail")
    with pytest.raises(ValueError, match="closed descriptor 'stderr'"):
        stream("fail", level="err")
