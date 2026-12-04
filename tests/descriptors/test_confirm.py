# tests/descriptors/test_confirm.py

from flyshell.descriptors import Confirm, confirm

import builtins
import io
import types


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
