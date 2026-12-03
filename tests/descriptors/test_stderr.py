# tests/descriptors/test_stderr.py

from flyshell import FlyCtx, get_ctx, set_ctx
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
    assert buf.getvalue() == "⚠️ Warning: deprecated flag\n"


def test_stderr_err_prefixes_error_label_when_tty():
    buf, sink = _make_tty_sink()
    stream = Stderr(sink)
    stream.err("file not found")
    assert buf.getvalue() == "Error: file not found\n"


def test_stderr_criterr_prefixes_critical_badge_when_tty():
    buf, sink = _make_tty_sink()
    stream = Stderr(sink)
    stream.criterr("database corrupted")
    assert buf.getvalue() == "❌ CRITICAL ERROR: database corrupted\n"


def test_stderr_call_with_explicit_level_kwarg_formats_when_tty():
    buf, sink = _make_tty_sink()
    stream = Stderr(sink)
    stream("disk low", level="warn")
    assert buf.getvalue() == "⚠️ Warning: disk low\n"


def test_stderr_severity_helpers_join_multiple_values_with_sep():
    buf, sink = _make_tty_sink()
    stream = Stderr(sink)
    stream.err("code", 404, sep=": ", end="!\n")
    assert buf.getvalue() == "Error: code: 404!\n"


def test_stderr_proxy_forwards_warn_err_and_criterr():
    buf, sink = _make_tty_sink()
    stderr.bind(sink)
    stderr.warn("w")
    stderr.err("e")
    stderr.criterr("c")
    assert buf.getvalue() == ("⚠️ Warning: w\n" "Error: e\n" "❌ CRITICAL ERROR: c\n")


def test_stderr_tee_mode_applies_severity_prefix_when_sys_stderr_is_tty(
    monkeypatch, capsys
):
    monkeypatch.setattr(sys.stderr, "isatty", lambda: True)
    buf = io.StringIO()
    stream = Stderr(buf, routing="tee")
    stream.warn("mirrored warning")
    assert (buf.getvalue(), capsys.readouterr().err) == (
        "⚠️ Warning: mirrored warning\n",
        "⚠️ Warning: mirrored warning\n",
    )


def test_stderr_warn_omits_prefix_when_not_tty():
    buf = io.StringIO()
    stream = Stderr(buf)
    stream.warn("raw warning")
    assert buf.getvalue() == "raw warning\n"


def test_stderr_err_omits_prefix_when_not_tty():
    buf = io.StringIO()
    stream = Stderr(buf)
    stream.err("raw error")
    assert buf.getvalue() == "raw error\n"


def test_stderr_criterr_omits_prefix_when_not_tty():
    buf = io.StringIO()
    stream = Stderr(buf)
    stream.criterr("raw critical")
    assert buf.getvalue() == "raw critical\n"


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


def test_stderr_call_rejects_unknown_level_even_when_not_tty():
    stream = Stderr(io.StringIO())
    with pytest.raises(ValueError, match="Invalid error severity level 'info'"):
        stream("note", level="info")


def test_stderr_warn_with_empty_message_still_renders_prefix_when_tty():
    buf, sink = _make_tty_sink()
    stream = Stderr(sink)
    stream.warn("")
    assert buf.getvalue() == "⚠️ Warning: \n"


def test_stderr_err_with_no_arguments_renders_prefix_and_newline_when_tty():
    buf, sink = _make_tty_sink()
    stream = Stderr(sink)
    stream.err()
    assert buf.getvalue() == "Error: \n"


def test_stderr_criterr_preserves_unicode_and_newlines_in_payload():
    buf, sink = _make_tty_sink()
    stream = Stderr(sink)
    stream.criterr("line 1\nline 2 café")
    assert buf.getvalue() == "❌ CRITICAL ERROR: line 1\nline 2 café\n"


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


def test_stderr_warn_raises_when_closed():
    stream = Stderr(io.StringIO())
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stderr'"):
        stream.warn("fail")


def test_stderr_err_raises_when_closed():
    stream = Stderr(io.StringIO())
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stderr'"):
        stream.err("fail")


def test_stderr_criterr_raises_when_closed():
    stream = Stderr(io.StringIO())
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stderr'"):
        stream.criterr("fail")


def test_stderr_call_with_level_raises_when_closed():
    stream = Stderr(io.StringIO())
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stderr'"):
        stream("fail", level="err")


def test_context_registers_stderr_at_fd_2():
    fd2 = get_ctx().get_fd(2)
    assert isinstance(fd2, Stderr)


def test_stderr_proxy_isolates_separate_flyctx_instances(tmp_path):
    ctx_a = FlyCtx(app_dir=tmp_path / "a")
    ctx_b = FlyCtx(app_dir=tmp_path / "b")
    buf_a = io.StringIO()
    buf_b = io.StringIO()
    set_ctx(ctx_a)
    stderr.bind(buf_a)
    stderr.err("only_a")
    set_ctx(ctx_b)
    stderr.bind(buf_b)
    stderr.warn("only_b")
    assert (buf_a.getvalue(), buf_b.getvalue()) == ("only_a\n", "only_b\n")


def test_context_reset_closes_old_stderr_and_installs_fresh_descriptor():
    ctx = get_ctx()
    old_fd2 = ctx.get_fd(2)
    ctx.reset()
    assert (old_fd2.closed, ctx.get_fd(2).closed) == (True, False)


def test_context_reset_restores_default_console_routing_on_stderr():
    stderr.bind(io.StringIO(), routing="capture")
    get_ctx().reset()
    assert stderr.routing == "console"


def test_stderr_routing_changes_do_not_bleed_into_another_context(tmp_path):
    ctx_a = FlyCtx(app_dir=tmp_path / "a")
    ctx_b = FlyCtx(app_dir=tmp_path / "b")
    set_ctx(ctx_a)
    stderr.set_routing("silent")
    set_ctx(ctx_b)
    assert stderr.routing == "console"


def test_stale_stderr_reference_remains_closed_after_context_reset():
    stale = stderr.descriptor
    get_ctx().reset()
    with pytest.raises(ValueError, match="closed descriptor 'stderr'"):
        stale.err("stale write")


def test_closing_stderr_in_one_context_leaves_other_context_open(tmp_path):
    ctx_a = FlyCtx(app_dir=tmp_path / "a")
    ctx_b = FlyCtx(app_dir=tmp_path / "b")
    set_ctx(ctx_a)
    stderr.close()
    set_ctx(ctx_b)
    assert stderr.closed is False
