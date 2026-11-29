# tests/native/write/test_rmdir.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge
from flyshell.native import diskops_guard as guard


def test_rmdir_empty_and_non_empty_with_force(tmp_path):
    empty_dir = tmp_path / "empty_folder"
    empty_dir.mkdir()
    exit_code, msg = native.RmDir().execute([str(empty_dir)])
    assert exit_code == 0
    assert "Removed directory" in msg
    assert not empty_dir.exists()
    non_empty = tmp_path / "full_folder"
    nested = non_empty / "sub_folder"
    nested.mkdir(parents=True)
    (nested / "item.txt").write_text("data", encoding="utf-8")
    exit_code2, msg2 = native.RmDir().execute([str(non_empty)])
    assert exit_code2 == 1
    assert "not empty" in msg2
    assert non_empty.exists()
    exit_code3, _ = native.RmDir().execute(["-f", str(non_empty)])
    assert exit_code3 == 0
    assert not non_empty.exists()


def test_rmdir_validation_guard_and_errors(tmp_path, monkeypatch):
    code_empty, msg_empty = native.RmDir().execute(["-f"])
    assert code_empty == 1
    assert "Target directory not specified" in msg_empty
    regular_file = tmp_path / "not_a_dir.txt"
    regular_file.write_text("hello", encoding="utf-8")
    assert bridge._native.rmdir(str(regular_file), False)[0] == -4
    exit_code, msg = native.RmDir().execute([str(tmp_path / "missing_folder")])
    assert exit_code == 1
    assert "not found" in msg
    protected = tmp_path / "protected_dir"
    protected.mkdir()
    monkeypatch.setattr(
        guard,
        "validate_delete_target",
        lambda path, raw: (1, "Blocked rmdir"),
    )
    code_guard, msg_guard = native.RmDir().execute([str(protected)])
    assert code_guard == 1
    assert msg_guard == "Blocked rmdir"
