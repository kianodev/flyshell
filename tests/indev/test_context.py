# tests/test_context.py

from flyshell.data.cache import StorageBuffer
from flyshell.indev.context import (
    FlyCtx,
    _resolve_app_dir,
    get_ctx,
    reset_ctx,
    set_ctx,
)

from pathlib import Path
import time


def test_flyctx_default_paths_and_metadata():
    ctx = FlyCtx()
    assert ctx.package_root.name == "flyshell"
    assert ctx.src_dir == ctx.package_root.parent
    assert ctx.project_root == ctx.src_dir.parent
    assert ctx.app_dir is not None
    assert ctx.file_path == ctx.app_dir / "flyshell.db"
    assert ctx.env_path == ctx.app_dir / "flyshell_keys.env"
    assert ctx.user_plugin_dir == ctx.app_dir / "plugins"
    assert ctx.session_cmd_count == 0
    assert ctx.plugins == {}
    assert ctx.reserved_names == set()
    assert ctx.initialised_dbs == set()
    assert ctx.db_buffers == {}
    assert ctx.readline is None


def test_flyctx_custom_app_dir_derives_child_paths(tmp_path):
    custom_app = tmp_path / "custom_flyshell"
    ctx = FlyCtx(app_dir=custom_app)
    assert ctx.app_dir == custom_app
    assert ctx.file_path == custom_app / "flyshell.db"
    assert ctx.env_path == custom_app / "flyshell_keys.env"
    assert ctx.user_plugin_dir == custom_app / "plugins"


def test_flyctx_explicit_child_paths_are_preserved(tmp_path):
    custom_db = tmp_path / "override.db"
    custom_env = tmp_path / "override.env"
    custom_plugins = tmp_path / "override_plugins"
    ctx = FlyCtx(
        app_dir=tmp_path,
        file_path=custom_db,
        env_path=custom_env,
        user_plugin_dir=custom_plugins,
    )
    assert ctx.file_path == custom_db
    assert ctx.env_path == custom_env
    assert ctx.user_plugin_dir == custom_plugins


def test_resolve_app_dir_per_platform(monkeypatch):
    fake_home = Path("/fake/home")
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: fake_home))
    monkeypatch.setenv("APPDATA", "/fake/appdata")
    assert _resolve_app_dir("Windows") == Path("/fake/appdata/Flyshell")
    assert _resolve_app_dir("Darwin") == (
        fake_home / "Library" / "Application Support" / "Flyshell"
    )
    monkeypatch.setenv("XDG_DATA_HOME", "/fake/xdg")
    assert _resolve_app_dir("Linux") == Path("/fake/xdg/Flyshell")
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    assert _resolve_app_dir("Linux") == (fake_home / ".local" / "share" / "Flyshell")


def test_flyctx_uptime_and_protected_dirs(tmp_path, monkeypatch):
    monkeypatch.setattr(time, "time", lambda: 1050.0)
    ctx = FlyCtx(app_dir=tmp_path, session_start_time=1000.0)
    assert ctx.uptime() == 50
    protected = ctx.protected_dirs()
    assert tmp_path.resolve() in protected
    assert ctx.package_root.resolve() in protected
    assert ctx.project_root.resolve() in protected


def test_flyctx_reset_clears_runtime_state(tmp_path):
    ctx = FlyCtx(app_dir=tmp_path)
    buf = StorageBuffer()
    buf.set_config("theme", "dark")
    ctx.db_buffers["main"] = buf
    ctx.plugins["demo"] = object()
    ctx.initialised_dbs.add("main")
    ctx.session_cmd_count = 12
    ctx.reset()
    assert buf.is_dirty is False
    assert ctx.db_buffers == {}
    assert ctx.plugins == {}
    assert ctx.initialised_dbs == set()
    assert ctx.session_cmd_count == 0


def test_context_var_get_set_and_reset(tmp_path):
    original = get_ctx()
    try:
        custom = FlyCtx(app_dir=tmp_path)
        set_ctx(custom)
        assert get_ctx() is custom

        fresh = reset_ctx()
        assert fresh is not custom
        assert get_ctx() is fresh
    finally:
        set_ctx(original)
