# tests/descriptors/stdout/test_stdout_stream.py

from flyshell.descriptors import Stdout

import io


def test_stdout_metadata_defaults():
    stream = Stdout()
    assert (stream.fd, stream.name, stream.mode) == (1, "stdout", "w")


def test_stdout_default_call_writes_to_sys_stdout(capsys):
    stream = Stdout()
    stream("hello flyshell")
    assert capsys.readouterr().out == "hello flyshell\n"


def test_stdout_rebind_to_none_restores_live_sys_stdout(capsys):
    buf = io.StringIO()
    stream = Stdout(buf)
    stream.bind(None)
    stream("back to console")
    assert (buf.getvalue(), capsys.readouterr().out) == ("", "back to console\n")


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
