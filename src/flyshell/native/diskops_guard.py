# src/flyshell/native/diskops_guard.py

from flyshell import constants as c

from pathlib import Path
import os


def validate_flyshell_target(
    target_path: Path, raw_target: str, label: str = "Target"
) -> tuple[int, str] | None:
    flyshell_dirs = [
        c.APP_DIR.resolve(),
        c.PACKAGE_ROOT.resolve(),
        c.PROJECT_ROOT.resolve(),
    ]
    for protected in flyshell_dirs:
        if target_path == protected or target_path.is_relative_to(protected):
            return (
                1,
                "\nSecurity Error: Flyshell has blocked this action.\n"
                f"{label} '{raw_target}' contains or belongs to Flyshell system files.\n"
                "If you wish to delete Flyshell, use the host.\n",
            )
    return None


def validate_delete_target(
    target_path: Path, raw_target: str
) -> tuple[int, str] | None:
    if target_path == target_path.parent or str(target_path) == target_path.anchor:
        return (
            1,
            "\nSecurity Error: Flyshell has blocked this action.\n"
            "You cannot delete the root filesystem directory.\n",
        )
    critical_system_dirs = [
        Path.home().parent.resolve(),
        Path.home().resolve(),
    ]
    if c.HOST_OS == "Windows":
        system_drive = os.environ.get("SystemDrive", "C:")
        critical_system_dirs.extend(
            [
                Path(f"{system_drive}\\Windows").resolve(),
                Path(f"{system_drive}\\Program Files").resolve(),
                Path(f"{system_drive}\\Program Files (x86)").resolve(),
            ]
        )
    else:
        critical_system_dirs.extend(
            [
                Path("/bin").resolve(),
                Path("/etc").resolve(),
                Path("/usr").resolve(),
                Path("/var").resolve(),
            ]
        )
    if target_path in critical_system_dirs:
        return (
            1,
            "\nSecurity Error: Flyshell has blocked this action.\n"
            f"Target '{raw_target}' is a protected operating system directory.\n",
        )
    if target_path == Path(os.getcwd()).resolve():
        return (
            1,
            "\nSystem Error: Cannot remove current working directory.\n"
            "Switch to a different directory using 'cd' first.\n",
        )
    return validate_flyshell_target(target_path, raw_target)
