# tests/data/test_env.py

from flyshell import data, get_ctx

from pathlib import Path
import pytest


@pytest.fixture
def env_file():
    return get_ctx().env_path


def test_read_env_file_ignores_comments_and_malformed_lines(env_file):
    env_file.write_text(
        "# Comments should be ignored\n"
        "sample_api_token=secret_123\n"
        "invalid_line_without_equals\n",
        encoding="utf-8",
    )
    assert data.read_env_file() == {"sample_api_token": "secret_123"}


def test_read_env_file_strips_quotes_from_values(env_file):
    env_file.write_text('sample_secondary_key="another_val"\n', encoding="utf-8")
    assert data.read_env_file() == {"sample_secondary_key": "another_val"}


def test_get_env_path_fallback_and_create_env():
    app_dir = get_ctx().app_dir
    assert data.get_env_path() == app_dir / "flyshell_keys.env"
    dot_env = app_dir / ".env"
    dot_env.write_text("FOO=bar\n", encoding="utf-8")
    assert data.get_env_path() == dot_env
    dot_env.unlink()
    data.create_env()
    assert (app_dir / "flyshell_keys.env").exists()


def test_set_and_delete_env_entry_edge_cases(monkeypatch, env_file):
    ok, msg = data.delete_env_entry("MISSING_KEY")
    assert ok is False
    assert "Environment file not found" in msg
    env_file.write_text("[WEATHER_KEY]=old\n", encoding="utf-8")
    ok_upd, status_upd = data.set_env_entry("weather_key", '"new_val"')
    assert (ok_upd, status_upd) == (True, "Updated")
    assert "weather_key=new_val" in env_file.read_text(encoding="utf-8")
    ok_miss, msg_miss = data.delete_env_entry("NO_SUCH_KEY")
    assert ok_miss is False
    assert "not found" in msg_miss

    def raise_write(*args, **kwargs):
        raise OSError("disk read-only")

    monkeypatch.setattr(Path, "write_text", raise_write)
    ok_err, msg_err = data.set_env_entry("ANY", "1")
    assert ok_err is False
    assert "Failed to write" in msg_err
