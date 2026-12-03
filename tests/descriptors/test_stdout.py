# tests/descriptors/test_stdout.py

from flyshell import FlyCtx, get_ctx, set_ctx
from flyshell.descriptors import Stdout, stdout

import io
import sys
import types
import pytest


def test_stdout_metadata_defaults():
    stream = Stdout()
    assert (stream.fd, stream.name, stream.mode) == (1, "stdout", "w")


def test_stdout_default_call_writes_to_sys_stdout(capsys):
    stream = Stdout()
    stream("hello flyshell")
    assert capsys.readouterr().out == "hello flyshell\n"


def test_stdout_call_formats_multiple_values_with_custom_sep_and_end():
    buf = io.StringIO()
    stream = Stdout(buf)
    stream("a", "b", "c", sep="-", end="!")
    assert buf.getvalue() == "a-b-c!"


def test_stdout_call_converts_non_string_values():
    buf = io.StringIO()
    stream = Stdout(buf)
    stream(42, True, None)
    assert buf.getvalue() == "42 True None\n"


def test_stdout_write_returns_character_count_and_writes_payload():
    buf = io.StringIO()
    stream = Stdout(buf)
    count = stream.write("abcde")
    assert (count, buf.getvalue()) == (5, "abcde")


def test_stdout_writelines_writes_all_items_sequentially():
    buf = io.StringIO()
    stream = Stdout(buf)
    stream.writelines(["line1\n", "line2\n"])
    assert buf.getvalue() == "line1\nline2\n"


def test_stdout_flush_invokes_target_flush():
    flushed = []
    fake_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: flushed.append(True),
    )
    stream = Stdout(fake_sink)
    stream.flush()
    assert flushed == [True]


def test_stdout_rebind_to_none_restores_live_sys_stdout(capsys):
    buf = io.StringIO()
    stream = Stdout(buf)
    stream.bind(None)
    stream("back to console")
    assert (buf.getvalue(), capsys.readouterr().out) == ("", "back to console\n")


def test_stdout_isatty_delegates_to_tty_sink():
    tty_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: None,
        isatty=lambda: True,
    )
    stream = Stdout(tty_sink)
    assert stream.isatty() is True


def test_stdout_proxy_delegates_to_active_context():
    buf = io.StringIO()
    stdout.bind(buf)
    stdout("via proxy")
    assert buf.getvalue() == "via proxy\n"


def test_stdout_stringio_sink_isatty_is_false():
    stream = Stdout(io.StringIO())
    assert stream.isatty() is False


def test_stdout_sink_without_isatty_attribute_defaults_to_false():
    bare_sink = types.SimpleNamespace(write=lambda s: len(s), flush=lambda: None)
    stream = Stdout(bare_sink)
    assert stream.isatty() is False


def test_stdout_closed_isatty_returns_false():
    tty_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: None,
        isatty=lambda: True,
    )
    stream = Stdout(tty_sink)
    stream.close()
    assert stream.isatty() is False


def test_stdout_call_with_no_arguments_writes_only_newline():
    buf = io.StringIO()
    stream = Stdout(buf)
    stream()
    assert buf.getvalue() == "\n"


def test_stdout_call_with_flush_true_flushes_target():
    flushed = []
    fake_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: flushed.append(True),
    )
    stream = Stdout(fake_sink)
    stream("urgent", flush=True)
    assert flushed == [True]


def test_stdout_call_with_flush_false_does_not_flush_target():
    flushed = []
    fake_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: flushed.append(True),
    )
    stream = Stdout(fake_sink)
    stream("buffered", flush=False)
    assert flushed == []


def test_stdout_unicode_and_emoji_payload():
    buf = io.StringIO()
    stream = Stdout(buf)
    stream("héllo 🚀")
    assert buf.getvalue() == "héllo 🚀\n"


def test_stdout_write_empty_string_returns_zero():
    buf = io.StringIO()
    stream = Stdout(buf)
    assert stream.write("") == 0


def test_stdout_write_rejects_non_string_with_type_error():
    stream = Stdout(io.StringIO())
    with pytest.raises(TypeError, match="write\\(\\) argument must be str, not bytes"):
        stream.write(b"raw bytes")


def test_stdout_writelines_rejects_non_string_element_with_type_error():
    stream = Stdout(io.StringIO())
    with pytest.raises(TypeError, match="write\\(\\) argument must be str, not int"):
        stream.writelines(["ok\n", 123])


def test_stdout_writelines_empty_iterable_writes_nothing():
    buf = io.StringIO()
    stream = Stdout(buf)
    stream.writelines([])
    assert buf.getvalue() == ""


def test_stdout_close_flushes_open_custom_sink_without_closing_sink():
    flushed = []
    sink = types.SimpleNamespace(
        closed=False,
        write=lambda s: len(s),
        flush=lambda: flushed.append(True),
    )
    stream = Stdout(sink)
    stream.close()
    assert (flushed, stream.closed) == ([True], True)


def test_stdout_close_skips_flush_if_underlying_sink_already_closed():
    buf = io.StringIO()
    stream = Stdout(buf)
    buf.close()
    stream.close()
    assert stream.closed is True


def test_stdout_close_does_not_close_sys_stdout():
    stream = Stdout()
    stream.close()
    assert sys.stdout.closed is False


def test_stdout_closed_raises_on_call():
    stream = Stdout(io.StringIO())
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stdout'"):
        stream("fail")


def test_stdout_closed_raises_on_write():
    stream = Stdout(io.StringIO())
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stdout'"):
        stream.write("fail")


def test_stdout_closed_raises_on_writelines():
    stream = Stdout(io.StringIO())
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stdout'"):
        stream.writelines(["fail\n"])


def test_stdout_closed_raises_on_flush():
    stream = Stdout(io.StringIO())
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stdout'"):
        stream.flush()


def test_stdout_closed_raises_on_bind():
    stream = Stdout(io.StringIO())
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stdout'"):
        stream.bind(None)


def test_context_reset_closes_old_stdout_and_installs_fresh_descriptor():
    ctx = get_ctx()
    old_fd1 = ctx.get_fd(1)
    ctx.reset()
    assert (old_fd1.closed, ctx.get_fd(1).closed) == (True, False)


def test_stdout_proxy_isolates_separate_flyctx_instances(tmp_path):
    ctx_a = FlyCtx(app_dir=tmp_path / "a")
    ctx_b = FlyCtx(app_dir=tmp_path / "b")
    buf_a = io.StringIO()
    buf_b = io.StringIO()
    set_ctx(ctx_a)
    stdout.bind(buf_a)
    stdout("only_a")
    set_ctx(ctx_b)
    stdout.bind(buf_b)
    stdout("only_b")
    assert (buf_a.getvalue(), buf_b.getvalue()) == ("only_a\n", "only_b\n")


def test_stdout_proxy_repr_includes_fd_and_target():
    assert "fd=1" in repr(stdout)


def test_stdout_default_routing_is_console():
    stream = Stdout()
    assert stream.routing == "console"


def test_stdout_capture_routing_writes_only_to_bound_sink(capsys):
    buf = io.StringIO()
    stream = Stdout(buf, routing="capture")
    stream("captured_only")
    assert (buf.getvalue(), capsys.readouterr().out) == ("captured_only\n", "")


def test_stdout_silent_routing_suppresses_console_output(capsys):
    stream = Stdout(routing="silent")
    stream("dropped")
    assert capsys.readouterr().out == ""


def test_stdout_tee_routing_writes_to_both_sink_and_sys_stdout(capsys):
    buf = io.StringIO()
    stream = Stdout(buf, routing="tee")
    stream("mirrored")
    assert (buf.getvalue(), capsys.readouterr().out) == ("mirrored\n", "mirrored\n")


def test_stdout_bind_with_routing_switches_sink_and_mode_atomically():
    buf = io.StringIO()
    stream = Stdout()
    stream.bind(buf, routing="capture")
    assert (stream.routing, stream.isatty()) == ("capture", False)


def test_stdout_proxy_exposes_routing_and_set_routing():
    buf = io.StringIO()
    stdout.bind(buf)
    stdout.set_routing("tee")
    assert stdout.routing == "tee"


def test_stdout_set_routing_rejects_unknown_mode():
    stream = Stdout()
    with pytest.raises(ValueError, match="Invalid output routing mode 'crap'"):
        stream.set_routing("crap")


def test_stdout_capture_routing_without_sink_raises_value_error():
    stream = Stdout()
    with pytest.raises(
        ValueError, match="Routing mode 'capture' requires a bound sink"
    ):
        stream.set_routing("capture")


def test_stdout_tee_routing_without_sink_raises_value_error():
    stream = Stdout()
    with pytest.raises(ValueError, match="Routing mode 'tee' requires a bound sink"):
        stream.set_routing("tee")


def test_stdout_init_with_capture_and_no_sink_raises_value_error():
    with pytest.raises(
        ValueError, match="Routing mode 'capture' requires a bound sink"
    ):
        Stdout(routing="capture")


def test_stdout_silent_routing_suppresses_bound_sink_writes():
    buf = io.StringIO()
    stream = Stdout(buf, routing="silent")
    stream("ignored")
    assert buf.getvalue() == ""


def test_stdout_silent_write_still_returns_character_count():
    stream = Stdout(routing="silent")
    assert stream.write("payload") == 7


def test_stdout_silent_flush_skips_underlying_target_flush():
    flushed = []
    fake_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: flushed.append(True),
    )
    stream = Stdout(fake_sink, routing="silent")
    stream.flush()
    assert flushed == []


def test_stdout_tee_flush_flushes_both_sink_and_sys_stdout(monkeypatch):
    events = []
    fake_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: events.append("sink"),
    )
    monkeypatch.setattr(sys.stdout, "flush", lambda: events.append("sys"))
    stream = Stdout(fake_sink, routing="tee")
    stream.flush()
    assert events == ["sink", "sys"]


def test_stdout_capture_isatty_is_false_even_when_sink_is_tty():
    tty_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: None,
        isatty=lambda: True,
    )
    stream = Stdout(tty_sink, routing="capture")
    assert stream.isatty() is False


def test_stdout_silent_isatty_is_false_even_when_sink_is_tty():
    tty_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: None,
        isatty=lambda: True,
    )
    stream = Stdout(tty_sink, routing="silent")
    assert stream.isatty() is False


def test_stdout_tee_isatty_reflects_sys_stdout_not_buffer(monkeypatch):
    monkeypatch.setattr(sys.stdout, "isatty", lambda: True)
    stream = Stdout(io.StringIO(), routing="tee")
    assert stream.isatty() is True


def test_stdout_bind_none_resets_capture_routing_back_to_console():
    stream = Stdout(io.StringIO(), routing="capture")
    stream.bind(None)
    assert stream.routing == "console"


def test_stdout_set_routing_raises_when_closed():
    stream = Stdout()
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stdout'"):
        stream.set_routing("silent")
