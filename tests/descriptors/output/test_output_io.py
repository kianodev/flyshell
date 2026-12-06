# tests/descriptors/output/test_output_io.py

from flyshell.descriptors import OutputStream, Stderr, Stdout

import io
import types
import pytest


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_call_formats_multiple_values_with_custom_sep_and_end(stream_cls):
    buf = io.StringIO()
    stream = stream_cls(buf)
    stream("a", "b", "c", sep="-", end="!")
    assert buf.getvalue() == "a-b-c!"


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_call_converts_non_string_values(stream_cls):
    buf = io.StringIO()
    stream = stream_cls(buf)
    stream(42, True, None)
    assert buf.getvalue() == "42 True None\n"


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_call_with_no_arguments_writes_only_newline(stream_cls):
    buf = io.StringIO()
    stream = stream_cls(buf)
    stream()
    assert buf.getvalue() == "\n"


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_unicode_and_emoji_payload(stream_cls):
    buf = io.StringIO()
    stream = stream_cls(buf)
    stream("héllo 🚀")
    assert buf.getvalue() == "héllo 🚀\n"


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_write_returns_character_count_and_writes_payload(stream_cls):
    buf = io.StringIO()
    stream = stream_cls(buf)
    count = stream.write("abcde")
    assert (count, buf.getvalue()) == (5, "abcde")


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_write_empty_string_returns_zero(stream_cls):
    buf = io.StringIO()
    stream = stream_cls(buf)
    assert stream.write("") == 0


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_write_rejects_non_string_with_type_error(stream_cls):
    stream = stream_cls(io.StringIO())
    with pytest.raises(TypeError, match="write\\(\\) argument must be str, not bytes"):
        stream.write(b"raw bytes")


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_writelines_writes_all_items_and_handles_empty(stream_cls):
    buf = io.StringIO()
    stream = stream_cls(buf)
    stream.writelines([])
    assert buf.getvalue() == ""
    stream.writelines(["line1\n", "line2\n"])
    assert buf.getvalue() == "line1\nline2\n"


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_writelines_rejects_non_string_element(stream_cls):
    stream = stream_cls(io.StringIO())
    with pytest.raises(TypeError, match="write\\(\\) argument must be str, not int"):
        stream.writelines(["ok\n", 123])


@pytest.mark.parametrize("stream_cls", [Stdout, Stderr])
def test_output_stream_flush_behavior_on_call_and_explicit_flush(stream_cls):
    flushed = []
    fake_sink = types.SimpleNamespace(
        write=lambda s: len(s),
        flush=lambda: flushed.append(True),
    )
    stream = stream_cls(fake_sink)
    stream("deferred", flush=False)
    assert flushed == []
    stream("urgent", flush=True)
    assert flushed == [True]
    stream.flush()
    assert flushed == [True, True]


def test_base_output_stream_unimplemented_default_stream_raises_not_implemented():
    stream = OutputStream()
    assert stream.mode == "w"
    with pytest.raises(NotImplementedError, match="OutputStream"):
        stream._default_stream()
    with pytest.raises(NotImplementedError, match="_default_stream"):
        stream("fail")
    with pytest.raises(NotImplementedError, match="_default_stream"):
        stream.write("fail")
    with pytest.raises(NotImplementedError, match="_default_stream"):
        stream.flush()
    with pytest.raises(NotImplementedError, match="_default_stream"):
        stream.isatty()
