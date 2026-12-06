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
    res_exact = guard.validate_flyshell_target(app_dir.resolve(), "app", label="Source")
    assert res_exact is not None
    assert res_exact[0] == 1
    assert "Source 'app'" in res_exact[1]

    nested = pkg_root / "core" / "parser.py"
    res_nested = guard.validate_flyshell_target(nested.resolve(), "parser.py")
    assert res_nested is not None
    assert "Security Error" in res_nested[1]
    sibling_prefix = tmp_path / "app_backup" / "notes.txt"
    assert guard.validate_flyshell_target(sibling_prefix.resolve(), "notes.txt") is None

    safe = tmp_path / "user_file.txt"
    assert guard.validate_flyshell_target(safe.resolve(), "user_file.txt") is None


def test_validate_guards_block_symlinks_pointing_into_protected_dirs(
    tmp_path, monkeypatch
):
    app_dir = tmp_path / "app"
    app_dir.mkdir()
    secret_db = app_dir / "flyshell.db"
    secret_db.write_text("db", encoding="utf-8")

    monkeypatch.setattr(get_ctx(), "app_dir", app_dir)

    link = tmp_path / "innocent_link.db"
    resolved_target = link.resolve()
    assert resolved_target == link.resolve()

    simulated_resolved = secret_db.resolve()

    res_flyshell = guard.validate_flyshell_target(
        simulated_resolved, "innocent_link.db"
    )
    assert res_flyshell is not None
    assert "Security Error" in res_flyshell[1]

    res_delete = guard.validate_delete_target(simulated_resolved, "innocent_link.db")
    assert res_delete is not None
    assert "Security Error" in res_delete[1]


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


def test_validate_delete_target_blocks_os_dirs_across_platforms(tmp_path, monkeypatch):
    fake_home = tmp_path / "users" / "kiano"
    fake_home.mkdir(parents=True)
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: fake_home))

    for posix_os in ("Linux", "Darwin"):
        monkeypatch.setattr(get_ctx(), "host_os", posix_os)
        for posix_dir in ("/bin", "/etc", "/usr", "/var"):
            res = guard.validate_delete_target(Path(posix_dir).resolve(), posix_dir)
            assert res is not None
            assert "protected operating system directory" in res[1]

    monkeypatch.setattr(get_ctx(), "host_os", "Windows")
    monkeypatch.setenv("SystemDrive", "D:")
    for win_dir in (
        "D:\\Windows",
        "D:\\Program Files",
        "D:\\Program Files (x86)",
    ):
        res_win = guard.validate_delete_target(Path(win_dir).resolve(), win_dir)
        assert res_win is not None
        assert "protected operating system directory" in res_win[1]


def test_validate_delete_target_blocks_cwd_and_allows_safe_paths(tmp_path, monkeypatch):
    fake_home = tmp_path / "users" / "kiano"
    work = fake_home / "work"
    safe_target = fake_home / "scratch" / "temp.txt"
    work.mkdir(parents=True)
    safe_target.parent.mkdir(parents=True)
    safe_target.write_text("ok", encoding="utf-8")

    monkeypatch.setattr(Path, "home", classmethod(lambda cls: fake_home))
    monkeypatch.chdir(work)

    res_cwd = guard.validate_delete_target(Path(os.getcwd()).resolve(), ".")
    assert res_cwd is not None
    assert res_cwd[0] == 1
    assert "Cannot remove current working directory" in res_cwd[1]

    assert guard.validate_delete_target(safe_target.resolve(), "temp.txt") is None
