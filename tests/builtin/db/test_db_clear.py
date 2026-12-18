# tests/builtin/db/test_db_clear.py

from flyshell import BasePlugin, builtin, data, get_ctx
from flyshell.descriptors import confirm

import pytest


def test_db_clear_when_clean_returns_no_changes_message(capsys):
    assert builtin.Db().execute(["clear"]) == 0
    captured = capsys.readouterr()
    assert "No pending database changes to clear." in captured.out
    assert captured.err == ""


def test_db_clear_rejects_unknown_argument(capsys):
    assert builtin.Db().execute(["clear", "--bad-flag"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Unknown argument '--bad-flag'" in captured.err


def test_db_clear_confirmation_cancel_and_confirm(monkeypatch, capsys):
    data.set_config("theme", "dark")
    data.append_history("dir", "2026-12-01T20:15:00Z")

    monkeypatch.setattr("builtins.input", lambda _: "n")
    assert builtin.Db().execute(["clear"]) == 1
    out_cancel = capsys.readouterr().out
    assert "Action cancelled." in out_cancel
    assert data.get_config("theme") == "dark"

    monkeypatch.setattr("builtins.input", lambda _: "  Y  ")
    assert builtin.Db().execute(["clear"]) == 0
    out_ok = capsys.readouterr().out
    assert "SUCCESS! Discarded uncommitted database changes:" in out_ok
    assert "Total changes discarded: 2" in out_ok
    assert data.get_config("theme") is None
    assert data.get_history() == []


@pytest.mark.parametrize("exc_cls", [KeyboardInterrupt, EOFError])
def test_db_clear_handles_input_interrupt_and_eof(monkeypatch, capsys, exc_cls):
    data.set_config("theme", "dark")

    def raise_exc(_):
        raise exc_cls()

    monkeypatch.setattr("builtins.input", raise_exc)
    assert builtin.Db().execute(["clear"]) == 1
    assert "Action cancelled." in capsys.readouterr().out
    assert data.get_config("theme") == "dark"


def test_db_clear_non_tty_without_force_writes_stderr_and_returns_one(capsys):
    data.set_config("theme", "dark")
    confirm.bind("y\n")
    assert builtin.Db().execute(["clear"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "non-TTY stream" in captured.err
    assert data.get_config("theme") == "dark"


@pytest.mark.parametrize("alias", ["clear", "discard", "reset"])
@pytest.mark.parametrize("flag", ["-f", "--force"])
def test_db_clear_force_aliases_and_flags_skip_prompt_and_reload_plugins(
    monkeypatch, capsys, alias, flag
):
    class DummyPlug(BasePlugin):
        def execute(self, args):
            return 0

    data.set_plugin_data("notes", "saved_key", "persisted")
    data.dump_cache()
    plug = DummyPlug({"plugin_name": "notes", "storage": {"saved_key": "persisted"}})
    monkeypatch.setitem(get_ctx().plugins, "notes", plug)
    plug.set_data("temp_key", "uncommitted")
    assert plug.get_data("temp_key") == "uncommitted"

    assert builtin.Db().execute([alias, flag]) == 0
    assert "Total changes discarded: 3" in capsys.readouterr().out
    assert plug.storage == {"saved_key": "persisted"}
