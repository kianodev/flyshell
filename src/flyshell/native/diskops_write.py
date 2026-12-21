# src/flyshell/native/diskops_write.py

from flyshell import BaseCmd
from flyshell.descriptors import confirm, stderr, stdout
from flyshell.native import diskops_bridge as bridge
from flyshell.native import diskops_guard as guard
from flyshell.native.legacy import diskops as legacy

from pathlib import Path


class Copy(BaseCmd):
    name = "cp"
    description = "Copy files or directories to a new destination"
    min_args = 2
    options = "Source, then destination"
    aliases = ["copy"]

    def execute(self, args: list[str]) -> int:
        force = ("-f" in args) or ("--force" in args)
        flags = {"-f", "--force"}
        path_tokens = [arg for arg in args if arg not in flags]
        if len(path_tokens) < 2:
            stderr.err("'cp' requires both a source and destination path.\n")
            return 1
        raw_src = path_tokens[0].strip("\"'")
        raw_dst = path_tokens[1].strip("\"'")
        src_path = Path(raw_src).expanduser().resolve()
        dst_path = Path(raw_dst).expanduser().resolve()
        if not src_path.exists():
            stderr.err(f"Source '{raw_src}' not found.\n")
            return 1
        if dst_path.exists() and dst_path.is_dir():
            final_dst = dst_path / src_path.name
        else:
            final_dst = dst_path
        if final_dst.exists() and not force:
            try:
                confirmed = confirm(
                    f"\nDestination '{final_dst.name}' already exists. Overwrite",
                    default=False,
                    force=force,
                )
            except RuntimeError as e:
                stderr.err(str(e))
                return 1
            if not confirmed:
                stdout("\nOperation cancelled. No files were copied.\n")
                return 0
        is_dir = src_path.is_dir()
        if bridge.has_native_support() and hasattr(bridge._native, "cp"):
            code, _ = bridge._native.cp(str(src_path), str(final_dst), force)
        else:
            code, _ = legacy.lgc_cp(src_path, final_dst, force)
        if code != 0:
            return bridge.emit_error(code, raw_src)
        if is_dir:
            stdout(f"\nSUCCESS! Copied directory '{src_path.name}' -> '{final_dst}'\n")
            return 0
        stdout(f"\nSUCCESS! Copied file '{src_path.name}' -> '{final_dst}'\n")
        return 0


class Move(BaseCmd):
    name = "mv"
    description = "Move or relocate files and directories"
    min_args = 2
    options = "Source, then destination"
    aliases = ["move"]

    def execute(self, args: list[str]) -> int:
        force = ("-f" in args) or ("--force" in args)
        flags = {"-f", "--force"}
        path_tokens = [arg for arg in args if arg not in flags]
        if len(path_tokens) < 2:
            stderr.err("'mv' requires both a source and a destination path.\n")
            return 1
        raw_src = path_tokens[0].strip("\"'")
        raw_dst = path_tokens[1].strip("\"'")
        src_path = Path(raw_src).expanduser().resolve()
        dst_path = Path(raw_dst).expanduser().resolve()
        if not src_path.exists():
            stderr.err(f"Source '{raw_src}' not found.\n")
            return 1
        if src_path == src_path.parent or str(src_path) == src_path.anchor:
            stderr.err("Flyshell has blocked moving the root filesystem.\n")
            return 1
        blocked = guard.validate_flyshell_target(src_path, raw_src, label="Source")
        if blocked is not None:
            code, msg = blocked
            stderr.err(msg.lstrip("\n"))
            return code
        if dst_path.exists() and dst_path.is_dir():
            final_dst = dst_path / src_path.name
        else:
            final_dst = dst_path
        if final_dst.exists() and not force:
            try:
                confirmed = confirm(
                    f"\nDestination '{final_dst.name}' already exists. Overwrite",
                    default=False,
                    force=force,
                )
            except RuntimeError as e:
                stderr.err(str(e))
                return 1
            if not confirmed:
                stdout("\nOperation cancelled. No files were moved.\n")
                return 0
        if bridge.has_native_support() and hasattr(bridge._native, "mv"):
            code, _ = bridge._native.mv(str(src_path), str(final_dst), force)
        else:
            code, _ = legacy.lgc_mv(src_path, final_dst, force)
        if code != 0:
            return bridge.emit_error(code, raw_src)
        stdout(f"\nSUCCESS! Moved '{src_path.name}' -> '{final_dst}'\n")
        return 0


class Rename(BaseCmd):
    name = "rename"
    description = "Rename a file or directory"
    min_args = 2
    options = "Old name, then new name"
    aliases = []

    def execute(self, args: list[str]) -> int:
        raw_src = args[0].strip("\"'")
        raw_new_name = args[1].strip("\"'")
        if raw_new_name in (".", "..") or "/" in raw_new_name or "\\" in raw_new_name:
            stderr.err("Invalid file name.\n")
            return 1
        src_path = Path(raw_src).expanduser().resolve()
        if not src_path.exists():
            stderr.err(f"Target '{raw_src}' not found.\n")
            return 1
        blocked = guard.validate_flyshell_target(src_path, raw_src)
        if blocked is not None:
            code, msg = blocked
            stderr.err(msg.lstrip("\n"))
            return code
        new_path = src_path.parent / raw_new_name
        if new_path.exists():
            stderr.err(
                f"An item named '{raw_new_name}' already exists in this folder.\n"
            )
            return 1
        if bridge.has_native_support() and hasattr(bridge._native, "rename"):
            code, _ = bridge._native.rename(str(src_path), str(new_path))
        else:
            code, _ = legacy.lgc_rename(src_path, new_path)
        if code != 0:
            return bridge.emit_error(code, raw_src)
        stdout(f"\nSUCCESS! Renamed '{src_path.name}' -> '{new_path.name}'\n")
        return 0


class Rm(BaseCmd):
    name = "rm"
    description = "Remove files from the filesystem"
    min_args = 1
    options = "Target file"
    aliases = ["del"]

    def execute(self, args: list[str]) -> int:
        force = ("-f" in args) or ("--force" in args)
        recursive = ("-r" in args) or ("--recursive" in args)
        flags = {"-f", "--force", "-r", "--recursive"}
        path_tokens = [arg for arg in args if arg not in flags]
        if not path_tokens:
            stderr.err("No target file or directory specified.\n")
            return 1
        raw_target = " ".join(path_tokens).strip("\"'")
        target_path = Path(raw_target).expanduser().resolve()
        if not target_path.exists():
            stderr.err(f"Target '{raw_target}' not found.\n")
            return 1
        blocked = guard.validate_delete_target(target_path, raw_target)
        if blocked is not None:
            code, msg = blocked
            stderr.err(msg.lstrip("\n"))
            return code
        is_directory = target_path.is_dir()
        if is_directory and not recursive:
            stderr.err(
                f"'{raw_target}' is a directory.\n"
                "Use '-r' or '--recursive' to remove directories.\n"
            )
            return 1
        if not force:
            target_type = "directory and all its contents" if is_directory else "file"
            try:
                confirmed = confirm(
                    f"\nAre you sure you want to permanently delete {target_type} '{raw_target}'",
                    default=False,
                    force=force,
                )
            except RuntimeError as e:
                stderr.err(str(e))
                return 1
            if not confirmed:
                stdout("\nOperation cancelled. No files were deleted.\n")
                return 0
        if bridge.has_native_support() and hasattr(bridge._native, "rm"):
            code, _ = bridge._native.rm(str(target_path), recursive)
        else:
            code, _ = legacy.lgc_rm(target_path, recursive)
        if code != 0:
            return bridge.emit_error(code, raw_target)
        if is_directory:
            stdout(
                f"\nSUCCESS! Deleted directory '{raw_target}' and all its contents.\n"
            )
            return 0
        stdout(f"\nSUCCESS! Deleted file '{raw_target}'\n")
        return 0


class RmDir(BaseCmd):
    name = "rmdir"
    description = "Remove the specified directory"
    min_args = 1
    options = "Target directory"
    aliases = []

    def execute(self, args: list[str]) -> int:
        force = ("-f" in args) or ("--force" in args)
        path_tokens = [arg for arg in args if arg not in ("-f", "--force")]
        if not path_tokens:
            stderr.err("Target directory not specified.\n")
            return 1
        raw_target = " ".join(path_tokens).strip("\"'")
        target_path = Path(raw_target).expanduser().resolve()
        if not target_path.exists():
            stderr.err(f"Target '{raw_target}' not found.\n")
            return 1
        blocked = guard.validate_delete_target(target_path, raw_target)
        if blocked is not None:
            code, msg = blocked
            stderr.err(msg.lstrip("\n"))
            return code
        if bridge.has_native_support() and hasattr(bridge._native, "rmdir"):
            code, _ = bridge._native.rmdir(str(target_path), force)
        else:
            code, _ = legacy.lgc_rmdir(target_path, force)
        if code != 0:
            if code == -6 and not force:
                stderr.err(
                    f"Directory '{raw_target}' is not empty.\n"
                    "Use '-f' or '--force' to remove a non-empty directory and its contents.\n"
                )
                return 1
            return bridge.emit_error(code, raw_target)
        stdout(f"\nSUCCESS! Removed directory '{raw_target}'\n")
        return 0
