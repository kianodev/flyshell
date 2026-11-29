# tests/native/write/test_rm.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge
from flyshell.native import diskops_guard as guard


def test_rm_file_with_force_and_interactive_confirmation(tmp_path, monkeypatch):
    f1 = tmp_path / "cancel_me.txt"
    f1.write_text("keep", encoding="utf-8")
    monkeypatch.setattr("builtins.input", lambda _: "n")
    code_cancel, msg_cancel = native.Rm().execute([str(f1)])
    assert code_cancel == 0
    assert "Operation cancelled" in msg_cancel
    assert f1.exists()

    def raise_eof(_):
        raise EOFError()

    monkeypatch.setattr("builtins.input", raise_eof)
    code_eof, msg_eof = native.Rm().execute([str(f1)])
    assert code_eof == 1
    assert "Deletion cancelled by user" in msg_eof
    monkeypatch.setattr("builtins.input", lambda _: "y")
    code_yes, msg_yes = native.Rm().execute([str(f1)])
    assert code_yes == 0
    assert "Deleted file" in msg_yes
    assert not f1.exists()


def test_rm_directory_requires_recursive_and_deletes_tree(tmp_path):
    target_dir = tmp_path / "sub_tree"
    (target_dir / "nested").mkdir(parents=True)
    (target_dir / "nested" / "file.txt").write_text("x", encoding="utf-8")
    exit_code, msg = native.Rm().execute(["-f", str(target_dir)])
    assert exit_code == 1
    assert "is a directory" in msg
    assert target_dir.exists()
    assert bridge._native.rm(str(target_dir), False)[0] == -3
    exit_code2, msg2 = native.Rm().execute(["-f", "-r", str(target_dir)])
    assert exit_code2 == 0
    assert "Deleted directory" in msg2
    assert not target_dir.exists()


def test_rm_missing_args_missing_target_and_guard(tmp_path, monkeypatch):
    code_empty, msg_empty = native.Rm().execute(["-f", "-r"])
    assert code_empty == 1
    assert "No target file or directory specified" in msg_empty
    code_miss, msg_miss = native.Rm().execute(["-f", str(tmp_path / "missing.txt")])
    assert code_miss == 1
    assert "not found" in msg_miss
    protected = tmp_path / "protected.txt"
    protected.write_text("x", encoding="utf-8")
    monkeypatch.setattr(
        guard,
        "validate_delete_target",
        lambda path, raw: (1, "Blocked delete"),
    )
    code_guard, msg_guard = native.Rm().execute(["-f", str(protected)])
    assert code_guard == 1
    assert msg_guard == "Blocked delete"
