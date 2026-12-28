# tests/descriptors/stderr/test_stderr_proxy.py

from flyshell import FlyCtx, get_ctx, set_ctx
from flyshell.descriptors import Stderr, stderr

import io
import types
import pytest


def test_stderr_proxy_repr_includes_fd_and_target():
    assert "fd=2" in repr(stderr)


def test_stderr_proxy_delegates_to_active_context():
    buf = io.StringIO()
    stderr.bind(buf)
    stderr("via proxy")
    assert buf.getvalue() == "via proxy\n"


def test_stderr_proxy_forwards_warn_err_and_criterr():
    buf = io.StringIO()
    sink = types.SimpleNamespace(
        write=buf.write,
        flush=buf.flush,
        isatty=lambda: True,
    )
    stderr.bind(sink)
    stderr.warn("w")
    stderr.err("e")
    stderr.criterr("c")
    out = buf.getvalue()
    assert "⚠️ Warning: w" in out
    assert "Error: e" in out
    assert "❌ CRITICAL ERROR: c" in out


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
