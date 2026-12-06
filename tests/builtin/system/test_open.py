# tests/builtin/system/test_open.py

from flyshell import builtin, get_ctx

import os
import subprocess


def test_open_empty_or_whitespace_returns_zero():
    for args in (['""'], ["   "]):
        code, msg = builtin.OpenFile().execute(args)
        assert code == 0
        assert msg == ""


def test_open_missing_target_returns_error(tmp_path, monkeypatch):
    monkeypatch.setattr("shutil.which", lambda _: None)
    missing = tmp_path / "ghost.pdf"

    code, msg = builtin.OpenFile().execute([str(missing)])
    assert code == 1
    assert "could not be found" in msg


def test_open_joins_multi_word_file_paths_and_strips_outer_quotes(
    tmp_path, monkeypatch
):
    monkeypatch.chdir(tmp_path)
    spaced_file = tmp_path / "annual report.txt"
    spaced_file.write_text("data", encoding="utf-8")
    launched = []

    monkeypatch.setattr(get_ctx(), "host_os", "Linux")
    monkeypatch.setattr(subprocess, "Popen", lambda cmd, **kwargs: launched.append(cmd))

    code, msg = builtin.OpenFile().execute(['"annual', 'report.txt"'])
    assert code == 0
    assert "SUCCESS! Launched 'annual report.txt'" in msg
    assert launched == [["xdg-open", "annual report.txt"]]


def test_open_local_directory_on_linux_calls_xdg_open(tmp_path, monkeypatch):
    folder = tmp_path / "projects"
    folder.mkdir()
    launched = []

    monkeypatch.setattr(get_ctx(), "host_os", "Linux")
    monkeypatch.setattr(subprocess, "Popen", lambda cmd, **kwargs: launched.append(cmd))

    code, msg = builtin.OpenFile().execute([str(folder)])
    assert code == 0
    assert "SUCCESS! Launched" in msg
    assert launched == [["xdg-open", str(folder)]]


def test_open_http_and_https_urls_on_darwin_calls_open(monkeypatch):
    launched = []
    monkeypatch.setattr(get_ctx(), "host_os", "Darwin")
    monkeypatch.setattr(subprocess, "Popen", lambda cmd, **kwargs: launched.append(cmd))

    for url in ("http://example.com", "https://example.com/docs"):
        code, msg = builtin.OpenFile().execute([url])
        assert code == 0
        assert "SUCCESS! Launched" in msg

    assert launched == [
        ["open", "http://example.com"],
        ["open", "https://example.com/docs"],
    ]


def test_open_binary_on_windows_calls_startfile(monkeypatch):
    started = []
    monkeypatch.setattr(get_ctx(), "host_os", "Windows")
    monkeypatch.setattr("shutil.which", lambda name: "C:\\Windows\\notepad.exe")
    monkeypatch.setattr(
        os, "startfile", lambda target: started.append(target), raising=False
    )

    code, msg = builtin.OpenFile().execute(["notepad"])
    assert code == 0
    assert "SUCCESS! Launched" in msg
    assert started == ["notepad"]


def test_open_launch_exception_returns_system_error(monkeypatch):
    monkeypatch.setattr(get_ctx(), "host_os", "Linux")

    def raise_popen(*args, **kwargs):
        raise OSError("no display")

    monkeypatch.setattr(subprocess, "Popen", raise_popen)

    code, msg = builtin.OpenFile().execute(["https://example.com"])
    assert code == 1
    assert "Failed to open" in msg
    assert "no display" in msg
