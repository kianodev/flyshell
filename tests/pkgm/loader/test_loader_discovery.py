# tests/pkgm/loader/test_loader_discovery.py

from flyshell import BasePlugin, get_ctx, pkgm


def test_loader_creates_missing_plugin_folder(tmp_path, monkeypatch, capsys):
    missing_dir = tmp_path / "brand_new_plugins"
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", missing_dir)
    pkgm.scan_plugins(plugin_folder=missing_dir)
    assert missing_dir.is_dir()
    assert "No plugins found." in capsys.readouterr().out


def test_loader_discovers_and_instantiates_single_file_plugin(tmp_path, monkeypatch):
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


def test_loader_discovers_directory_plugin_with_plugin_py(tmp_path, monkeypatch):
    pkg_dir = tmp_path / "dir_tool"
    pkg_dir.mkdir()
    (pkg_dir / "plugin.py").write_text(
        "from flyshell import BasePlugin\n"
        "class DirToolPlugin(BasePlugin):\n"
        "    name = 'Dir Tool'\n"
        "    def execute(self, args): return 0\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    assert "dir_tool" in get_ctx().plugins
    assert get_ctx().plugins["dir_tool"].name == "Dir Tool"


def test_loader_skips_private_hidden_non_python_and_empty_dirs(
    tmp_path, monkeypatch, capsys
):
    (tmp_path / "_private.py").write_text(
        "from flyshell import BasePlugin\n"
        "class Priv(BasePlugin):\n"
        "    def execute(self, args): return 0\n",
        encoding="utf-8",
    )
    (tmp_path / "notes.txt").write_text("not python", encoding="utf-8")
    hidden_dir = tmp_path / ".hidden_plug"
    hidden_dir.mkdir()
    (hidden_dir / "plugin.py").write_text(
        "from flyshell import BasePlugin\n"
        "class Hidden(BasePlugin):\n"
        "    def execute(self, args): return 0\n",
        encoding="utf-8",
    )
    empty_dir = tmp_path / "no_entry_dir"
    empty_dir.mkdir()

    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    assert get_ctx().plugins == {}
    assert "No plugins loaded." in capsys.readouterr().out


def test_loader_ignores_module_without_base_plugin_subclass(
    tmp_path, monkeypatch, capsys
):
    (tmp_path / "utility.py").write_text(
        "class NotAPlugin:\n" "    def execute(self, args): return 0\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(get_ctx(), "user_plugin_dir", tmp_path)
    pkgm.scan_plugins(plugin_folder=tmp_path)
    assert get_ctx().plugins == {}
    assert "No plugins loaded." in capsys.readouterr().out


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
