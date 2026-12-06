# tests/pkgm/loader/test_loader_ctx_unload.py

from flyshell import BasePlugin, data, get_ctx, pkgm


def test_scan_plugins_uses_ctx_user_plugin_dir_and_populates_reserved_names(
    tmp_path, monkeypatch
):
    ctx = get_ctx()
    ctx.reserved_names.clear()
    monkeypatch.setattr(ctx, "user_plugin_dir", tmp_path)

    (tmp_path / "default_dir_plug.py").write_text(
        "from flyshell import BasePlugin\n"
        "class DefaultDirPlugin(BasePlugin):\n"
        "    def execute(self, args): return 0\n",
        encoding="utf-8",
    )
    pkgm.scan_plugins()
    assert "default_dir_plug" in ctx.plugins
    assert "echo" in ctx.reserved_names


def test_loader_populates_plugin_context_paths_storage_and_api_keys(
    tmp_path, monkeypatch
):
    env_path = get_ctx().env_path
    env_path.write_text("dummy_token=token123\n", encoding="utf-8")
    data.set_plugin_data("dummy", "saved_pref", "dark")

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
    assert plugin.api_keys_data == {"token": "token123"}
    assert plugin.get_api_key("token") == "token123"
    assert plugin.get_data("saved_pref") == "dark"


def test_build_context_handles_none_file_path():
    ctx_dict = pkgm.build_context("standalone", "standalone_dir", file_path=None)
    assert ctx_dict["file_path"] is None
    assert ctx_dict["plugin_name"] == "standalone"
    assert ctx_dict["plugin_dir_name"] == "standalone_dir"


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
    assert get_ctx().plugins == {}


def test_unload_plugins_skips_objects_without_on_unload(monkeypatch):
    monkeypatch.setattr(get_ctx(), "plugins", {"bare": object()})
    pkgm.unload_plugins()
    assert get_ctx().plugins == {}
