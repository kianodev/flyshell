# src/flyshell/builtin/pkg.py

from flyshell import BaseCmd, ParentCmd, get_ctx, pkgm
from flyshell.descriptors import stderr, stdout


class PkgApi(BaseCmd):
    name: str = "api"
    description: str = "View configured package/plugin API keys"
    min_args: int = 1
    options: str = "'add'/'del'/'edit'/'view', then package name and key name details"
    aliases: list[str] = ["keys"]

    def execute(self, args: list[str]) -> int:
        arg = args[0]
        remaining_args = args[1:]
        match arg:
            case "add" | "edit":
                if len(remaining_args) < 3:
                    stderr.err("Define a package name, a key name and a value.")
                    return 1
                plugin_name = remaining_args[0]
                key_name = remaining_args[1]
                val = " ".join(remaining_args[2:])
                code, output = pkgm.set_plugin_api_key(plugin_name, key_name, val)
                if code == 0:
                    stdout(f"\n{output}\n")
                else:
                    stderr.err(output)
                return code
            case "del" | "rm":
                if len(remaining_args) < 2:
                    stderr.err("Define a package name and a key name for deletion.")
                    return 1
                plugin_name = remaining_args[0]
                key_name = remaining_args[1]
                code, output = pkgm.remove_plugin_api_key(plugin_name, key_name)
                if code == 0:
                    stdout(f"\n{output}\n")
                else:
                    stderr.err(output)
                return code
            case "view":
                if not remaining_args:
                    code, output = pkgm.get_all_keys()
                else:
                    package_name = remaining_args[0]
                    code, output = pkgm.get_plugin_keys_formatted(package_name)
                if code == 0:
                    stdout(f"\n{output}\n")
                else:
                    stderr.err(output)
                return code
            case _:
                stderr.err(f"Unknown target '{arg}'")
                return 1


class PkgPlugins(BaseCmd):
    name = "plugins"
    description = "Display installed plugins and their details"
    min_args = 0
    options = None
    aliases = ["plugin"]

    def execute(self, args: list[str]) -> tuple[int, str]:
        plugins = get_ctx().plugins
        lines = ["\nInstalled Plugins:"]
        if plugins:
            for name, plugin in plugins.items():
                p_name = getattr(plugin, "name", name)
                p_desc = getattr(plugin, "description", "No description provided.")
                lines.append(f"Plugin '{name}' [{p_name}]: {p_desc}")
        else:
            lines.append("No plugins installed.")
        lines.append(f"\nTotal available plugins: {len(plugins)}\n")
        return (0, "\n".join(lines))


class Pkg(ParentCmd):
    name: str = "pkg"
    description: str = "Manage Flyshell packages, plugins, and dependencies"
    aliases: list[str] = ["package"]

    def get_subcommands(self) -> list[BaseCmd]:
        return [
            PkgApi(),
            PkgPlugins(),
        ]
