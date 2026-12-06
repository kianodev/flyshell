# src/flyshell/startup/checks.py

from flyshell import constants as c
from flyshell import BaseCmd, ParentCmd, core, data, get_ctx, native
from flyshell.core import registry
import flyshell

from pathlib import Path
import importlib
import importlib.metadata
import importlib.util
import os
import pkgutil
import re
import sys

try:
    import tomllib
# Python 3.10 fallback
# remove v1.8.0b now 3.10 is deprecated
except ModuleNotFoundError:
    tomllib = None

_SKIP_PREFIXES = ("flyshell.bin",)
_PKG_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*")


def check_modules() -> bool:
    print("\nFlyshell will now verify internal modules.")
    src_dir = get_ctx().src_dir
    if src_dir is not None and str(src_dir) not in sys.path:
        sys.path.insert(0, str(src_dir))
    loaded: list[str] = []
    failed: list[tuple[str, Exception]] = []

    def _on_walk_error(name: str) -> None:
        failed.append((name, ImportError(f"Failed to inspect package '{name}'")))

    for mod_info in pkgutil.walk_packages(
        flyshell.__path__, prefix="flyshell.", onerror=_on_walk_error
    ):
        mod_name = mod_info.name
        if any(
            mod_name == prefix or mod_name.startswith(f"{prefix}.")
            for prefix in _SKIP_PREFIXES
        ):
            continue
        try:
            importlib.import_module(mod_name)
            loaded.append(mod_name)
        except Exception as e:
            failed.append((mod_name, e))
    if failed:
        print("\nCRITICAL BOOT ERROR: One or more internal modules failed to load.")
    for mod_name in loaded:
        print(f"✅ {mod_name} - Module loaded")
    for mod_name, err in failed:
        print(f"❌ {mod_name} - IMPORT FAILED ({err})")
    return len(failed) == 0


def _validate_command(cmd_obj: object, label: str) -> list[str]:
    errors: list[str] = []
    if not isinstance(cmd_obj, BaseCmd):
        return [f"'{label}' is not a BaseCmd instance."]
    if not isinstance(cmd_obj.name, str) or not cmd_obj.name.strip():
        errors.append(f"'{cmd_obj.__class__.__name__}' has no valid command name.")
    if type(cmd_obj).execute is BaseCmd.execute:
        errors.append(
            f"Command '{cmd_obj.name}' ({cmd_obj.__class__.__name__}) does not implement execute()."
        )
    if isinstance(cmd_obj, ParentCmd):
        sub_registry = getattr(cmd_obj, "_sub_registry", {})
        if not sub_registry:
            errors.append(
                f"Parent command '{cmd_obj.name}' has no registered subcommands."
            )
        seen_subs = set()
        for sub_key, sub_cmd in sub_registry.items():
            if sub_cmd in seen_subs:
                continue
            seen_subs.add(sub_cmd)
            errors.extend(_validate_command(sub_cmd, f"{cmd_obj.name} {sub_key}"))
    return errors


def check_registry() -> bool:
    print("\nFlyshell will now verify the command registry.")
    issues: list[str] = list(registry.REGISTRY_COLLISIONS)
    verified: list[str] = []
    if not registry.COMMAND_REGISTRY:
        issues.append("Command registry is empty.")
    seen_cmds = set()
    for key, cmd_obj in registry.COMMAND_REGISTRY.items():
        if cmd_obj in seen_cmds:
            continue
        seen_cmds.add(cmd_obj)
        cmd_issues = _validate_command(cmd_obj, key)
        if cmd_issues:
            issues.extend(cmd_issues)
        else:
            verified.append(cmd_obj.name)
    if issues:
        print("\nCRITICAL BOOT ERROR: Command registry validation failed.")
    else:
        get_ctx().reserved_names = set(registry.COMMAND_REGISTRY.keys())
    for cmd_name in verified:
        print(f"✅ {cmd_name} - Command verified")
    for issue in issues:
        print(f"❌ {issue}")
    return len(issues) == 0


def check_environment() -> bool:
    host_os = get_ctx().host_os
    if host_os not in c.SUPPORTED_OS:
        print(f"\nCRITICAL ERROR: Host operating system '{host_os}' is not supported.")
        print("Flyshell cannot launch because your operating system is not supported.")
        return False
    if sys.version_info < c.SUPPORTED_PYTHON:
        print(
            "\nCRITICAL ERROR: Your Python version is too old to be supported by Flyshell."
        )
        print("Flyshell cannot launch because it requires Python 3.11 or newer.")
        print(
            "Note: Python 3.10 users can still run Flyshell builds prior to v1.8.0a-b320."
        )
        return False
    print(f"\nYour OS '{host_os}' is compatible with Flyshell.")
    return True


def check_metadata() -> None:
    print("\nFlyshell will now verify package metadata.")
    try:
        installed_version = importlib.metadata.version("flyshell")
        if installed_version == c.VERSION:
            print(f"✅ Package Metadata - Flyshell v{installed_version} verified")
        else:
            print(
                f"⚠️ Package Metadata - Version mismatch (installed: {installed_version}, runtime: {c.VERSION})"
            )
    except importlib.metadata.PackageNotFoundError:
        print(
            "⚠️ Package Metadata - Distribution metadata not found (running from source)"
        )


def check_storage() -> bool:
    print("\nFlyshell will now verify application storage.")
    ctx = get_ctx()
    assert ctx.app_dir is not None
    assert ctx.file_path is not None
    try:
        ctx.app_dir.mkdir(parents=True, exist_ok=True)
        if not os.access(ctx.app_dir, os.W_OK):
            print(
                f"\nCRITICAL BOOT ERROR: Application directory '{ctx.app_dir}' is not writable."
            )
            return False
        print(f"✅ {ctx.app_dir} - Storage directory writable")
        data.initialise(ctx.file_path)
        with data.get_connection(ctx.file_path) as conn:
            result = conn.execute("PRAGMA quick_check;").fetchone()
            if not result or result[0] != "ok":
                detail = result[0] if result else "unknown error"
                print(
                    f"\nCRITICAL BOOT ERROR: Database integrity check failed ({detail})."
                )
                return False
        print(f"✅ {ctx.file_path} - Database healthy")
        return True
    except Exception as e:
        print(f"\nCRITICAL BOOT ERROR: Storage verification failed ({e}).")
        return False


def _extract_dev_dependencies(pyproject_path: Path) -> list[str]:
    if tomllib is None or not pyproject_path.exists():
        return []
    try:
        parsed = tomllib.loads(pyproject_path.read_text(encoding="utf-8"))
    except Exception:
        return []

    raw_specs: list[str] = []
    opt_deps = parsed.get("project", {}).get("optional-dependencies", {})
    if isinstance(opt_deps, dict):
        for group_specs in opt_deps.values():
            if isinstance(group_specs, list):
                raw_specs.extend(s for s in group_specs if isinstance(s, str))

    dep_groups = parsed.get("dependency-groups", {})
    if isinstance(dep_groups, dict):
        for group_specs in dep_groups.values():
            if isinstance(group_specs, list):
                raw_specs.extend(s for s in group_specs if isinstance(s, str))

    seen: set[str] = set()
    names: list[str] = []
    for spec in raw_specs:
        match = _PKG_NAME_RE.match(spec.strip())
        if not match:
            continue
        pkg_name = match.group(0)
        key = pkg_name.lower().replace("_", "-")
        if key not in seen:
            seen.add(key)
            names.append(pkg_name)
    return names


def check_optional_features() -> None:
    project_root = get_ctx().project_root
    assert project_root is not None
    pyproject_path = project_root / "pyproject.toml"
    is_dev_checkout = pyproject_path.exists()
    if is_dev_checkout:
        tests_dir = project_root / "tests"
        if tests_dir.exists():
            print(
                "\nFlyshell will now check internal additional packages and features. These are not required."
            )
            for path in sorted(tests_dir.rglob("test_*.py")):
                rel_parts = path.relative_to(project_root).with_suffix("").parts
                test_mod = ".".join(rel_parts)
                print(f"✅ {test_mod} - Test found")
            if importlib.util.find_spec("pytest") is not None:
                print("✅ Your tests can be run using Pytest.")
            else:
                print("⚠️ Your tests cannot be run as Pytest is not installed.")
        dev_deps = _extract_dev_dependencies(pyproject_path)
        if dev_deps:
            print("\nFlyshell will now check development dependencies.")
            for dep in dev_deps:
                try:
                    dist = importlib.metadata.distribution(dep)
                    print(f"✅ {dep} (v{dist.version}) - Dev dependency installed")
                except importlib.metadata.PackageNotFoundError:
                    print(f"⚠️ {dep} - Dev dependency not installed")
        c_src_dir = project_root / "c_src"
        print("\nFlyshell will now check C source files and packaging artifacts.")
        if c_src_dir.exists():
            c_files = sorted(
                p for p in c_src_dir.rglob("*") if p.suffix in (".c", ".h")
            )
            if c_files:
                for path in c_files:
                    rel_parts = path.relative_to(project_root).with_suffix("").parts
                    c_mod = ".".join(rel_parts)
                    print(f"✅ {c_mod} - C source found ({path.suffix})")
            else:
                print("⚠️ c_src - Directory exists but contains no .c or .h files")
        else:
            print("⚠️ c_src - C source directory not found")
        for artifact in ("pyproject.toml", "setup.py", "README.md", "LICENSE"):
            artifact_path = project_root / artifact
            if artifact_path.exists():
                print(f"✅ {artifact} - Packaging artifact found")
            else:
                print(f"⚠️ {artifact} - Packaging artifact missing")
    print(
        "\nFlyshell will now check external additional packages and features. These are not required."
    )
    if core.check_readline():
        print(
            "✅ Terminal Readline - Available (Use arrow keys to navigate input history)"
        )
    else:
        print(
            "⚠️ Terminal Readline - Unavailable (This does not affect your performance)"
        )
    if native.has_native_support():
        print(
            "\n✅ C Extensions Available - Native C binaries are present and will be used where applicable.\n"
        )
    else:
        print(
            "\n⚠️ C Extensions Unavailable - Flyshell will revert to legacy Python objects where applicable.\n"
        )


def run_preflight() -> bool:
    if not check_modules():
        print("\nFlyshell cannot launch until the above module errors are resolved.")
        return False
    if not check_registry():
        print("\nFlyshell cannot launch until command registry errors are resolved.")
        return False
    if not check_environment():
        return False
    check_metadata()
    if not check_storage():
        print("\nFlyshell cannot launch until application storage issues are resolved.")
        return False
    check_optional_features()
    return True
