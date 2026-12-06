# tests/descriptors/stdin/test_stdin_lifecycle.py

from flyshell import FlyCtx, get_ctx, set_ctx
from flyshell.descriptors import Stdin, stdin

import pytest


def test_stdin_closed_isatty_returns_false():
    stream = Stdin()
    stream.close()
    assert stream.isatty() is False


def test_stdin_closed_raises_on_call():
    stream = Stdin("data\n")
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stdin'"):
        stream()


def test_stdin_closed_raises_on_readline():
    stream = Stdin("data\n")
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stdin'"):
        stream.readline()


def test_stdin_closed_raises_on_read():
    stream = Stdin("data\n")
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stdin'"):
        stream.read()


def test_stdin_closed_raises_on_bind():
    stream = Stdin()
    stream.close()
    with pytest.raises(ValueError, match="closed descriptor 'stdin'"):
        stream.bind("new\n")


def test_stdin_proxy_delegates_to_active_context():
    stdin.bind("from_proxy\n")
    assert stdin() == "from_proxy"


def test_context_get_fd_raises_key_error_for_unregistered_fd():
    with pytest.raises(KeyError, match="File descriptor 99"):
        get_ctx().get_fd(99)


def test_context_reset_closes_old_stdin_and_installs_fresh_descriptor():
    ctx = get_ctx()
    old_fd0 = ctx.get_fd(0)
    ctx.reset()
    assert old_fd0.closed is True and ctx.get_fd(0).closed is False


def test_stdin_proxy_isolates_separate_flyctx_instances(tmp_path):
    ctx_a = FlyCtx(app_dir=tmp_path / "a")
    ctx_b = FlyCtx(app_dir=tmp_path / "b")
    set_ctx(ctx_a)
    stdin.bind("from_a\n")
    set_ctx(ctx_b)
    assert stdin.isatty() is True
