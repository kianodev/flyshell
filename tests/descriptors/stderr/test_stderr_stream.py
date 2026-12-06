# tests/descriptors/stderr/test_stderr_stream.py

from flyshell.descriptors import Stderr, stdout

import io
import types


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
    stderr_stream = Stderr()
    stderr_stream("visible error")
    assert (out_buf.getvalue(), capsys.readouterr().err) == ("", "visible error\n")
