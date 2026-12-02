# tests/pkgm/test_loader.py

from flyshell import BasePlugin, get_ctx, pkgm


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


def test_loader_discovers_and_instantiates_valid_plugin(tmp_path, monkeypatch):
    valid_plugin = tmp_path / "sample.py"
    valid_plugin.write_text(
        "from flyshell import BasePlugin\n"
        "class SamplePlugin(BasePlugin):\n"
        "    name = 'Sample Tool'\n"
        "    description = 'Testing tool'\n"
        "    def execute(self, args):\n"
        "        return (0, 'done')\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    assert "sample" in get_ctx().plugins
    plugin_instance = get_ctx().plugins["sample"]
    assert isinstance(plugin_instance, BasePlugin)
    assert plugin_instance.name == "Sample Tool"


def test_loader_handles_broken_plugin_gracefully(tmp_path, monkeypatch):
    broken_plugin = tmp_path / "broken.py"
    broken_plugin.write_text("import non_existent_library_12345\n", encoding="utf-8")
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    assert "broken" not in get_ctx().plugins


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


def test_unload_plugins_calls_on_unload_even_if_one_raises(monkeypatch):
    unloaded = []

    class BrokenUnloadPlugin(BasePlugin):
        def execute(self, args):
            return 0

        def on_unload(self):
            unloaded.append("broken")
            raise RuntimeError("cleanup failed")

    class HealthyUnloadPlugin(BasePlugin):
        def execute(self, args):
            return 0

        def on_unload(self):
            unloaded.append("healthy")

    p1 = BrokenUnloadPlugin({"plugin_name": "p1"})
    p2 = HealthyUnloadPlugin({"plugin_name": "p2"})
    monkeypatch.setattr(get_ctx(), "plugins", {"p1": p1, "p2": p2})
    pkgm.unload_plugins()
    assert unloaded == ["broken", "healthy"]


def test_unload_plugins_clears_registry(monkeypatch):
    class HealthyUnloadPlugin(BasePlugin):
        def execute(self, args):
            return 0

    p1 = HealthyUnloadPlugin({"plugin_name": "p1"})
    monkeypatch.setattr(get_ctx(), "plugins", {"p1": p1})
    pkgm.unload_plugins()
    assert get_ctx().plugins == {}


def test_loader_ignores_imported_plugin_subclasses(tmp_path, monkeypatch):
    helper_file = tmp_path / "_helper.py"
    helper_file.write_text(
        "from flyshell import BasePlugin\n"
        "class ImportedPlugin(BasePlugin):\n"
        "    identifier = 'imported_one'\n"
        "    def execute(self, args): pass\n",
        encoding="utf-8",
    )
    main_file = tmp_path / "real_plug.py"
    main_file.write_text(
        "from _helper import ImportedPlugin\n"
        "class RealPlugin(ImportedPlugin):\n"
        "    identifier = 'real_one'\n"
        "    def execute(self, args): pass\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    assert "real_one" in get_ctx().plugins
    assert "imported_one" not in get_ctx().plugins


def test_loader_handles_on_load_exception_gracefully(tmp_path, monkeypatch):
    crashing_plugin = tmp_path / "crash_init.py"
    crashing_plugin.write_text(
        "from flyshell import BasePlugin\n"
        "class CrashInitPlugin(BasePlugin):\n"
        "    def on_load(self):\n"
        "        raise RuntimeError('boom in on_load')\n"
        "    def execute(self, args): pass\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    assert "crash_init" not in get_ctx().plugins


def test_loader_populates_plugin_context_paths(tmp_path, monkeypatch):
    env_path = get_ctx().env_path
    env_path.write_text("dummy_token=token123\n", encoding="utf-8")
    plugin_file = tmp_path / "dummy.py"
    plugin_file.write_text(
        "from flyshell import BasePlugin\n"
        "class DummyPlugin(BasePlugin):\n"
        "    api_keys = ['token']\n"
        "    def execute(self, args): return 0\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    plugin = get_ctx().plugins["dummy"]
    assert plugin.context["plugin_name"] == "dummy"
    assert plugin.context["plugin_dir_name"] == "dummy"
    assert plugin.context["file_path"] == str(plugin_file)
    assert plugin.context["env_path"] == str(env_path)


def test_loader_injects_plugin_api_keys(tmp_path, monkeypatch):
    get_ctx().env_path.write_text("dummy_token=token123\n", encoding="utf-8")
    plugin_file = tmp_path / "dummy.py"
    plugin_file.write_text(
        "from flyshell import BasePlugin\n"
        "class DummyPlugin(BasePlugin):\n"
        "    api_keys = ['token']\n"
        "    def execute(self, args): return 0\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    plugin = get_ctx().plugins["dummy"]
    assert plugin.api_keys_data == {"token": "token123"}
    assert plugin.get_api_key("token") == "token123"


def test_loader_creates_missing_plugin_folder_and_loads_directory_plugin(
    tmp_path, monkeypatch, capsys
):
    missing_dir = tmp_path / "brand_new_plugins"
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", missing_dir)
    pkgm.scan_plugins(plugin_folder=missing_dir)
    assert missing_dir.is_dir()
    assert "No plugins found." in capsys.readouterr().out

    pkg_dir = missing_dir / "dir_tool"
    pkg_dir.mkdir()
    (pkg_dir / "plugin.py").write_text(
        "from flyshell import BasePlugin\n"
        "class DirToolPlugin(BasePlugin):\n"
        "    name = 'Dir Tool'\n"
        "    def execute(self, args): return 0\n",
        encoding="utf-8",
    )
    pkgm.scan_plugins(plugin_folder=missing_dir)
    assert "dir_tool" in get_ctx().plugins
    assert get_ctx().plugins["dir_tool"].name == "Dir Tool"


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
    assert "Collision Error" in capsys.readouterr().out
