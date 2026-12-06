# tests/core/dispatcher/test_dispatcher_line.py

from flyshell import core


def test_execute_line_runs_both_on_semicolon(monkeypatch):
    executed = []

    def mock_execute_single(raw_cmd):
        executed.append(raw_cmd)
        return 1

    monkeypatch.setattr(core.dispatcher, "execute_single", mock_execute_single)
    core.execute_line("fail ; second")
    assert executed == ["fail", "second"]


def test_execute_line_runs_second_when_and_succeeds(monkeypatch):
    executed = []

    def mock_execute_single(raw_cmd):
        executed.append(raw_cmd)
        return 0

    monkeypatch.setattr(core.dispatcher, "execute_single", mock_execute_single)
    core.execute_line("ok && second")
    assert executed == ["ok", "second"]


def test_execute_line_short_circuits_on_and_failure(monkeypatch):
    executed = []

    def mock_execute_single(raw_cmd):
        executed.append(raw_cmd)
        return 1

    monkeypatch.setattr(core.dispatcher, "execute_single", mock_execute_single)
    core.execute_line("fail && success")
    assert executed == ["fail"]


def test_execute_line_short_circuits_on_or_success(monkeypatch):
    executed = []

    def mock_execute_single(raw_cmd):
        executed.append(raw_cmd)
        return 0

    monkeypatch.setattr(core.dispatcher, "execute_single", mock_execute_single)
    core.execute_line("first || second")
    assert executed == ["first"]


def test_execute_line_chaining_cascades(monkeypatch):
    executed = []

    def mock_execute_single(raw_cmd):
        executed.append(raw_cmd)
        return 0 if raw_cmd == "ok" else 1

    monkeypatch.setattr(core.dispatcher, "execute_single", mock_execute_single)
    core.execute_line("ok || fallback && never_run")
    assert executed == ["ok"]
