# tests/descriptors/confirm/test_confirm_lifecycle.py

from flyshell import FlyCtx, get_ctx, set_ctx
from flyshell.descriptors import Confirm, confirm

import io
import types
import pytest


def _tty_stream(lines: list[str]) -> types.SimpleNamespace:
    buf = io.StringIO("".join(f"{line}\n" for line in lines))
    return types.SimpleNamespace(
        readline=buf.readline,
        isatty=lambda: True,
    )


def test_confirm_isatty_returns_false_when_closed():
    desc = Confirm(_tty_stream(["y"]))
    desc.close()
    assert desc.isatty() is False


def test_confirm_closed_raises_value_error_on_call():
    desc = Confirm(_tty_stream(["y"]))
    desc.close()
    with pytest.raises(ValueError, match="closed descriptor 'confirm'"):
        desc("Fail?")


def test_confirm_closed_raises_value_error_even_when_force_true():
    desc = Confirm()
    desc.close()
    with pytest.raises(ValueError, match="closed descriptor 'confirm'"):
        desc("Fail?", force=True)


def test_confirm_closed_raises_value_error_on_bind():
    desc = Confirm()
    desc.close()
    with pytest.raises(ValueError, match="closed descriptor 'confirm'"):
        desc.bind(None)


def test_confirm_proxy_repr_includes_fd_and_target():
    assert "fd=3" in repr(confirm)


def test_confirm_proxy_delegates_to_active_context():
    confirm.bind(_tty_stream(["y"]))
    assert confirm("Delete item?") is True


def test_context_registers_confirm_at_fd_3():
    fd3 = get_ctx().get_fd(3)
    assert isinstance(fd3, Confirm)


def test_confirm_proxy_isolates_separate_flyctx_instances(tmp_path):
    ctx_a = FlyCtx(app_dir=tmp_path / "a")
    ctx_b = FlyCtx(app_dir=tmp_path / "b")
    set_ctx(ctx_a)
    confirm.bind(_tty_stream(["y"]))
    set_ctx(ctx_b)
    confirm.bind(_tty_stream(["n"]))
    set_ctx(ctx_a)
    res_a = confirm("Proceed A?")
    set_ctx(ctx_b)
    res_b = confirm("Proceed B?")
    assert (res_a, res_b) == (True, False)


def test_context_reset_closes_old_confirm_and_installs_fresh_descriptor():
    ctx = get_ctx()
    old_fd3 = ctx.get_fd(3)
    ctx.reset()
    assert (old_fd3.closed, ctx.get_fd(3).closed) == (True, False)


def test_context_reset_detaches_custom_confirm_stream():
    confirm.bind(_tty_stream(["y"]))
    get_ctx().reset()
    assert confirm.descriptor._buffer is None


def test_confirm_binding_does_not_bleed_into_another_context(tmp_path):
    ctx_a = FlyCtx(app_dir=tmp_path / "a")
    ctx_b = FlyCtx(app_dir=tmp_path / "b")
    set_ctx(ctx_a)
    confirm.bind("non_tty\n")
    set_ctx(ctx_b)
    assert confirm.isatty() is True


def test_stale_confirm_reference_remains_closed_after_context_reset():
    stale = confirm.descriptor
    get_ctx().reset()
    with pytest.raises(ValueError, match="closed descriptor 'confirm'"):
        stale("Stale prompt?")


def test_closing_confirm_in_one_context_leaves_other_context_open(tmp_path):
    ctx_a = FlyCtx(app_dir=tmp_path / "a")
    ctx_b = FlyCtx(app_dir=tmp_path / "b")
    set_ctx(ctx_a)
    confirm.close()
    set_ctx(ctx_b)
    assert confirm.closed is False
