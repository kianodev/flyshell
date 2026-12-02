# tests/native/test_diskops_guard.py

from flyshell import get_ctx
from flyshell.native import diskops_guard as guard

from pathlib import Path
import os


def test_validate_flyshell_target_blocks_protected_dirs(tmp_path, monkeypatch):
    app_dir = tmp_path / "app"
    pkg_root = tmp_path / "pkg"
    proj_root = tmp_path / "proj"
    for d in (app_dir, pkg_root, proj_root):
        d.mkdir()

    ctx = get_ctx()
    monkeypatch.setattr(ctx, "app_dir", app_dir)
    monkeypatch.setattr(ctx, "package_root", pkg_root)
    monkeypatch.setattr(ctx, "project_root", proj_root)

    # Exact protected dir and nested child are blocked
    res_exact = guard.validate_flyshell_target(app_dir.resolve(), "app", label="Source")
    assert res_exact is not None
    assert res_exact[0] == 1
    assert "Source 'app'" in res_exact[1]

    nested = pkg_root / "core" / "parser.py"
    res_nested = guard.validate_flyshell_target(nested.resolve(), "parser.py")
    assert res_nested is not None
    assert "Security Error" in res_nested[1]

    # Outside path is allowed
    safe = tmp_path / "user_file.txt"
    assert guard.validate_flyshell_target(safe.resolve(), "user_file.txt") is None


def test_validate_delete_target_blocks_root_and_home(tmp_path, monkeypatch):
    fake_home = tmp_path / "users" / "kiano"
    fake_home.mkdir(parents=True)
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: fake_home))

    root = Path(tmp_path.anchor)
    res_root = guard.validate_delete_target(root, str(root))
    assert res_root is not None
    assert "root filesystem directory" in res_root[1]

    res_home = guard.validate_delete_target(fake_home.resolve(), "~")
    assert res_home is not None
    assert "protected operating system directory" in res_home[1]

    res_home_parent = guard.validate_delete_target(fake_home.parent.resolve(), "/users")
    assert res_home_parent is not None
    assert "protected operating system directory" in res_home_parent[1]


def test_validate_delete_target_blocks_os_dirs_windows_and_posix(tmp_path, monkeypatch):
    fake_home = tmp_path / "users" / "kiano"
    fake_home.mkdir(parents=True)
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: fake_home))

    monkeypatch.setattr(get_ctx(), "host_os", "Linux")
    res_etc = guard.validate_delete_target(Path("/etc").resolve(), "/etc")
    assert res_etc is not None
    assert "protected operating system directory" in res_etc[1]

    monkeypatch.setattr(get_ctx(), "host_os", "Windows")
    monkeypatch.setenv("SystemDrive", "C:")
    res_win = guard.validate_delete_target(Path("C:\\Windows").resolve(), "C:\\Windows")
    assert res_win is not None
    assert "protected operating system directory" in res_win[1]


def test_validate_delete_target_blocks_current_working_directory(tmp_path, monkeypatch):
    work = tmp_path / "work"
    work.mkdir()
    monkeypatch.chdir(work)

    res = guard.validate_delete_target(Path(os.getcwd()).resolve(), ".")
    assert res is not None
    assert res[0] == 1
    assert "Cannot remove current working directory" in res[1]
