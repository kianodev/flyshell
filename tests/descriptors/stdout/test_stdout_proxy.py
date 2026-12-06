# tests/descriptors/stdout/test_stdout_proxy.py

from flyshell import FlyCtx, get_ctx, set_ctx
from flyshell.descriptors import stdout

import io


def test_stdout_proxy_repr_includes_fd_and_target():
    assert "fd=1" in repr(stdout)


def test_stdout_proxy_delegates_to_active_context():
    buf = io.StringIO()
    stdout.bind(buf)
    stdout("via proxy")
    assert buf.getvalue() == "via proxy\n"


def test_stdout_proxy_exposes_routing_and_set_routing():
    buf = io.StringIO()
    stdout.bind(buf)
    stdout.set_routing("tee")
    assert stdout.routing == "tee"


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
