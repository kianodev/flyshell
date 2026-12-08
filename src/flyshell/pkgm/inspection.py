# src/flyshell/pkgm/inspection.py

from flyshell import get_ctx
from flyshell.descriptors import stderr, stdout

from typing import Any
import importlib.util


def check_module_installed(module_name: str) -> bool:
    try:
        spec = importlib.util.find_spec(module_name)
        return spec is not None
    except (ModuleNotFoundError, ValueError):
        return False


def verify_plugin_dependencies(plugin: Any) -> tuple[list[str], list[str]]:
    declared = getattr(plugin, "third_pty_libs", None) or []
    installed = []
    missing = []
    for dep in declared:
        if check_module_installed(dep):
            installed.append(dep)
        else:
            missing.append(dep)
    return installed, missing


def check_all_plugin_dependencies() -> dict[str, list[str]]:
    plugins = get_ctx().plugins
    if not plugins:
        return {}
    stdout("\nFlyshell will now check plugin third-party dependencies.")
    plugins_with_deps = False
    all_missing: dict[str, list[str]] = {}
    for identifier, plugin in plugins.items():
        declared = getattr(plugin, "third_pty_libs", None) or []
        if not declared:
            continue
        plugins_with_deps = True
        installed, missing = verify_plugin_dependencies(plugin)
        stdout(f"\nPlugin: {plugin.name} ({identifier})")
        for dep in installed:
            stdout(f"✅ {dep} - Dependency found")
        for dep in missing:
            stderr.warn(f"{dep} - DEPENDENCY NOT FOUND")
            stderr(f"Install using: 'sys pip install {dep}' once system has booted.")
        if missing:
            all_missing[identifier] = missing
    if not plugins_with_deps:
        stdout("✅ No third-party dependencies required for any loaded plugins.")
    return all_missing
