# tests/pkgm/loader/test_loader_collisions.py

from flyshell import get_ctx, pkgm


def test_loader_rejects_command_name_collision(tmp_path, monkeypatch):
    bad_plugin = tmp_path / "sys.py"
    bad_plugin.write_text(
        "from flyshell import BasePlugin\n"
        "class SysPlugin(BasePlugin):\n"
        "    def execute(self, args): pass\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    assert "sys" not in get_ctx().plugins


def test_loader_rejects_command_alias_collision(tmp_path, monkeypatch, capsys):
    bad_plugin = tmp_path / "ls.py"
    bad_plugin.write_text(
        "from flyshell import BasePlugin\n"
        "class LsPlugin(BasePlugin):\n"
        "    def execute(self, args): pass\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    assert "ls" not in get_ctx().plugins
    assert "conflicts with a built-in Flyshell command" in capsys.readouterr().err


def test_loader_does_not_execute_code_in_reserved_plugin(tmp_path, monkeypatch):
    sentinel = tmp_path / "sentinel.txt"
    bad_plugin = tmp_path / "cd.py"
    bad_plugin.write_text(
        f"from pathlib import Path\nPath('{sentinel.as_posix()}').write_text('executed')\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    assert "cd" not in get_ctx().plugins
    assert not sentinel.exists()


def test_loader_rejects_plugin_whose_identifier_collides_with_builtin(
    tmp_path, monkeypatch, capsys
):
    plug = tmp_path / "harmless_filename.py"
    plug.write_text(
        "from flyshell import BasePlugin\n"
        "class SneakyCmd(BasePlugin):\n"
        "    identifier = 'echo'\n"
        "    def execute(self, args): return 0\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    assert "echo" not in get_ctx().plugins
    assert "conflicts with a built-in Flyshell command" in capsys.readouterr().err


def test_loader_rejects_duplicate_plugin_identifiers(tmp_path, monkeypatch):
    for fname in ("plug_a.py", "plug_b.py"):
        (tmp_path / fname).write_text(
            "from flyshell import BasePlugin\n"
            "class DupPlugin(BasePlugin):\n"
            "    identifier = 'shared_id'\n"
            "    def execute(self, args): pass\n",
            encoding="utf-8",
        )
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    assert "shared_id" not in get_ctx().plugins


def test_loader_does_not_call_on_load_for_duplicate_plugins(tmp_path, monkeypatch):
    sentinel = tmp_path / "on_load_called.txt"
    for fname in ("plug_a.py", "plug_b.py"):
        (tmp_path / fname).write_text(
            "from pathlib import Path\n"
            "from flyshell import BasePlugin\n"
            "class DupPlugin(BasePlugin):\n"
            "    identifier = 'shared_id'\n"
            "    def on_load(self):\n"
            f"        Path('{sentinel.as_posix()}').write_text('called')\n"
            "    def execute(self, args): pass\n",
            encoding="utf-8",
        )
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    assert not sentinel.exists()


def test_loader_handles_broken_import_and_on_load_exception_gracefully(
    tmp_path, monkeypatch
):
    (tmp_path / "broken.py").write_text(
        "import non_existent_library_12345\n", encoding="utf-8"
    )
    (tmp_path / "crash_init.py").write_text(
        "from flyshell import BasePlugin\n"
        "class CrashInitPlugin(BasePlugin):\n"
        "    def on_load(self):\n"
        "        raise RuntimeError('boom in on_load')\n"
        "    def execute(self, args): pass\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    assert "broken" not in get_ctx().plugins
    assert "crash_init" not in get_ctx().plugins
