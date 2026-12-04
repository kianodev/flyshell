# tests/descriptors/test_confirm.py

from flyshell import FlyCtx, get_ctx, set_ctx
from flyshell.descriptors import Confirm, confirm, stdin

import builtins
import io
import types
import pytest


def _tty_stream(lines: list[str]) -> types.SimpleNamespace:
    buf = io.StringIO("".join(f"{line}\n" for line in lines))
    return types.SimpleNamespace(
        readline=buf.readline,
        isatty=lambda: True,
    )


def test_confirm_metadata_defaults():
    desc = Confirm()
    assert (desc.fd, desc.name, desc.mode) == (3, "confirm", "rw")


def test_confirm_accepts_lowercase_y():
    desc = Confirm(_tty_stream(["y"]))
    assert desc("Proceed?") is True


def test_confirm_accepts_uppercase_yes_with_whitespace():
    desc = Confirm(_tty_stream(["  YES  "]))
    assert desc("Proceed?") is True


def test_confirm_rejects_lowercase_n():
    desc = Confirm(_tty_stream(["n"]))
    assert desc("Proceed?") is False


def test_confirm_rejects_uppercase_no_with_whitespace():
    desc = Confirm(_tty_stream(["  No  "]))
    assert desc("Proceed?") is False


def test_confirm_empty_input_uses_default_true():
    desc = Confirm(_tty_stream([""]))
    assert desc("Continue", default=True) is True


def test_confirm_empty_input_uses_default_false():
    desc = Confirm(_tty_stream([""]))
    assert desc("Continue", default=False) is False


def test_confirm_proxy_delegates_to_active_context():
    confirm.bind(_tty_stream(["y"]))
    assert confirm("Delete item?") is True


def test_confirm_format_prompt_appends_y_upper_n_lower_when_default_true():
    assert Confirm._format_prompt("Continue", default=True) == "Continue [Y/n]: "


def test_confirm_format_prompt_appends_y_lower_n_upper_when_default_false():
    assert Confirm._format_prompt("Delete", default=False) == "Delete [y/N]: "


def test_confirm_format_prompt_appends_equal_case_when_default_none():
    assert Confirm._format_prompt("Confirm", default=None) == "Confirm [y/n]: "


def test_confirm_format_prompt_preserves_existing_colon_or_question_mark():
    assert (
        Confirm._format_prompt("Are you sure [y/n]?:", default=False),
        Confirm._format_prompt("Proceed?", default=True),
    ) == ("Are you sure [y/n]?: ", "Proceed? ")


def test_confirm_format_prompt_handles_empty_prompt_string():
    assert Confirm._format_prompt("", default=False) == "[y/N]: "


def test_confirm_passes_formatted_prompt_to_prompt_fn():
    seen = []
    desc = Confirm(prompt_fn=lambda p: seen.append(p) or "y")
    result = desc("Overwrite file", default=False)
    assert (result, seen) == (True, ["Overwrite file [y/N]: "])


def test_confirm_uses_builtin_input_when_unbound(monkeypatch):
    seen = []
    monkeypatch.setattr(builtins, "input", lambda p: seen.append(p) or "yes")
    desc = Confirm()
    assert (desc("Launch"), seen) == (True, ["Launch [y/N]: "])


def test_confirm_non_strict_returns_false_on_unrecognised_input():
    desc = Confirm(_tty_stream(["maybe"]))
    assert desc("Proceed?", strict=False) is False


def test_confirm_non_strict_returns_false_on_empty_input_when_default_is_none():
    desc = Confirm(_tty_stream([""]))
    assert desc("Proceed?", default=None, strict=False) is False


def test_confirm_strict_reprompts_until_valid_affirmative_answer():
    answers = iter(["invalid", "", "YES"])
    prompts = []
    desc = Confirm(prompt_fn=lambda p: prompts.append(p) or next(answers))
    result = desc("Confirm", default=None, strict=True)
    assert (result, len(prompts)) == (True, 3)


def test_confirm_strict_reprompts_until_valid_negative_answer():
    answers = iter(["huh", "no"])
    prompts = []
    desc = Confirm(prompt_fn=lambda p: prompts.append(p) or next(answers))
    result = desc("Confirm", default=None, strict=True)
    assert (result, len(prompts)) == (False, 2)


def test_confirm_strict_accepts_blank_enter_when_default_is_bool():
    prompts = []
    desc = Confirm(prompt_fn=lambda p: prompts.append(p) or "")
    result = desc("Confirm", default=True, strict=True)
    assert (result, len(prompts)) == (True, 1)


def test_confirm_bind_with_new_prompt_fn_overrides_previous_prompt_fn():
    desc = Confirm(prompt_fn=lambda _: "n")
    desc.bind(None, prompt_fn=lambda _: "y")
    assert desc("Retry?") is True


def test_confirm_bind_none_clears_custom_prompt_fn_when_not_resupplied(monkeypatch):
    monkeypatch.setattr(builtins, "input", lambda _: "n")
    desc = Confirm(prompt_fn=lambda _: "y")
    desc.bind(None)
    assert desc("Fallback?") is False


def test_confirm_proxy_repr_includes_fd_and_target():
    assert "fd=3" in repr(confirm)


def test_confirm_force_true_returns_true_without_prompting():
    called = []
    desc = Confirm(prompt_fn=lambda p: called.append(p) or "n")
    assert (desc("Wipe everything?", force=True), called) == (True, [])


def test_confirm_force_true_bypasses_non_tty_bound_string():
    desc = Confirm("n\n")
    assert desc("Overwrite?", force=True) is True


def test_confirm_force_true_bypasses_piped_stdin():
    stdin.bind("piped_data\n")
    desc = Confirm()
    assert desc("Delete?", force=True) is True


def test_confirm_isatty_returns_true_when_unbound_and_stdin_is_tty():
    assert Confirm().isatty() is True


def test_confirm_raises_runtime_error_when_bound_to_non_tty_string():
    desc = Confirm("y\n")
    with pytest.raises(RuntimeError, match="non-TTY stream"):
        desc("Proceed?")


def test_confirm_raises_runtime_error_when_stdin_is_piped():
    stdin.bind("y\n")
    desc = Confirm()
    with pytest.raises(RuntimeError, match="non-TTY stream"):
        desc("Proceed?")


def test_confirm_isatty_returns_false_when_stdin_is_piped():
    stdin.bind("piped\n")
    assert Confirm().isatty() is False


def test_confirm_isatty_returns_false_when_bound_to_stringio():
    assert Confirm(io.StringIO("y\n")).isatty() is False


def test_confirm_isatty_returns_false_when_closed():
    desc = Confirm(_tty_stream(["y"]))
    desc.close()
    assert desc.isatty() is False


def test_confirm_returns_false_on_keyboard_interrupt():
    def raise_interrupt(_: str) -> str:
        raise KeyboardInterrupt()

    desc = Confirm(prompt_fn=raise_interrupt)
    assert desc("Abort?", default=True) is False


def test_confirm_returns_false_on_eof_error_from_prompt_fn():
    def raise_eof(_: str) -> str:
        raise EOFError()

    desc = Confirm(prompt_fn=raise_eof)
    assert desc("Abort?", default=True) is False


def test_confirm_returns_false_on_empty_tty_buffer_eof():
    desc = Confirm(_tty_stream([]))
    assert desc("Abort?", default=True) is False


def test_confirm_strict_mode_exits_cleanly_as_false_on_eof_after_invalid_input():
    desc = Confirm(_tty_stream(["invalid"]))
    assert desc("Confirm?", default=None, strict=True) is False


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
