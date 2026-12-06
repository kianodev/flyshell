# tests/builtin/db/test_db_clear.py

from flyshell import BasePlugin, builtin, data, get_ctx

import pytest


def test_db_clear_when_clean_returns_no_changes_message():
    code, msg = builtin.Db().execute(["clear"])
    assert code == 0
    assert "No pending database changes to clear." in msg


def test_db_clear_rejects_unknown_argument():
    code, msg = builtin.Db().execute(["clear", "--bad-flag"])
    assert code == 1
    assert "Unknown argument '--bad-flag'" in msg


def test_db_clear_confirmation_cancel_and_confirm(monkeypatch):
    data.set_config("theme", "dark")
    data.append_history("dir", "2026-12-01T20:15:00Z")

    monkeypatch.setattr("builtins.input", lambda _: "n")
    code_cancel, msg_cancel = builtin.Db().execute(["clear"])
    assert code_cancel == 1
    assert "Action cancelled." in msg_cancel
    assert data.get_config("theme") == "dark"

    monkeypatch.setattr("builtins.input", lambda _: "  Y  ")
    code_ok, msg_ok = builtin.Db().execute(["clear"])
    assert code_ok == 0
    assert "SUCCESS! Discarded uncommitted database changes:" in msg_ok
    assert "Total changes discarded: 2" in msg_ok
    assert data.get_config("theme") is None
    assert data.get_history() == []


@pytest.mark.parametrize("exc_cls", [KeyboardInterrupt, EOFError])
def test_db_clear_handles_input_interrupt_and_eof(monkeypatch, exc_cls):
    data.set_config("theme", "dark")

    def raise_exc(_):
        raise exc_cls()

    monkeypatch.setattr("builtins.input", raise_exc)
    code, msg = builtin.Db().execute(["clear"])
    assert code == 1
    assert "Action cancelled." in msg
    assert data.get_config("theme") == "dark"


@pytest.mark.parametrize("alias", ["clear", "discard", "reset"])
@pytest.mark.parametrize("flag", ["-f", "--force"])
def test_db_clear_force_aliases_and_flags_skip_prompt_and_reload_plugins(
    monkeypatch, alias, flag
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

    code, msg = builtin.Db().execute([alias, flag])
    assert code == 0
    assert "Total changes discarded: 3" in msg
    assert plug.storage == {"saved_key": "persisted"}
