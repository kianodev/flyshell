# tests/native/write/test_mv.py

from flyshell import native
from flyshell.descriptors import confirm
from flyshell.native import diskops_bridge as bridge
from flyshell.native import diskops_guard as guard

from pathlib import Path


def test_mv_file_and_directory_into_parent(tmp_path, capsys):
    src_file = tmp_path / "move_src.txt"
    src_file.write_text("relocate me", encoding="utf-8")
    dst_file = tmp_path / "move_dst.txt"

    exit_code = native.Move().execute([str(src_file), str(dst_file)])
    assert exit_code == 0
    assert "Moved" in capsys.readouterr().out
    assert not src_file.exists()
    assert dst_file.read_text(encoding="utf-8") == "relocate me"

    src_dir = tmp_path / "dir_to_move"
    src_dir.mkdir()
    (src_dir / "item.txt").write_text("inside", encoding="utf-8")
    target_parent = tmp_path / "dest_holder"
    target_parent.mkdir()

    exit_code2 = native.Move().execute([str(src_dir), str(target_parent)])
    assert exit_code2 == 0
    assert not src_dir.exists()
    assert (target_parent / "dir_to_move" / "item.txt").read_text(
        encoding="utf-8"
    ) == "inside"


def test_mv_interactive_overwrite_prompts_and_force(tmp_path, monkeypatch, capsys):
    dst_file = tmp_path / "move_dst.txt"
    dst_file.write_text("original", encoding="utf-8")
    replacement = tmp_path / "new_src.txt"
    replacement.write_text("overwritten", encoding="utf-8")

    monkeypatch.setattr("builtins.input", lambda _: "n")
    code_cancel = native.Move().execute([str(replacement), str(dst_file)])
    assert code_cancel == 0
    assert "Operation cancelled" in capsys.readouterr().out
    assert replacement.exists()

    def raise_interrupt(_):
        raise KeyboardInterrupt()

    monkeypatch.setattr("builtins.input", raise_interrupt)
    code_int = native.Move().execute([str(replacement), str(dst_file)])
    assert code_int == 0
    assert "Operation cancelled" in capsys.readouterr().out

    confirm.bind("y\n")
    code_nontty = native.Move().execute([str(replacement), str(dst_file)])
    assert code_nontty == 1
    assert "non-TTY stream" in capsys.readouterr().err

    exit_code = native.Move().execute(["-f", str(replacement), str(dst_file)])
    assert exit_code == 0
    assert not replacement.exists()
    assert dst_file.read_text(encoding="utf-8") == "overwritten"


def test_mv_guards_and_error_cases(tmp_path, monkeypatch, capsys):
    code_args = native.Move().execute(["-f", "only_one"])
    assert code_args == 1
    assert "requires both a source and a destination path" in capsys.readouterr().err

    exit_code = native.Move().execute(
        [str(tmp_path / "missing.txt"), str(tmp_path / "out.txt")]
    )
    assert exit_code == 1
    assert "not found" in capsys.readouterr().err
    root = Path(tmp_path.anchor)
    code_root = native.Move().execute([str(root), str(tmp_path / "out")])
    assert code_root == 1
    assert "blocked moving the root filesystem" in capsys.readouterr().err
    protected = tmp_path / "protected.txt"
    protected.write_text("x", encoding="utf-8")
    monkeypatch.setattr(
        guard,
        "validate_flyshell_target",
        lambda path, raw, label="Target": (1, f"Blocked {label}"),
    )
    code_guard = native.Move().execute([str(protected), str(tmp_path / "out.txt")])
    assert code_guard == 1
    assert "Blocked Source" in capsys.readouterr().err

    a = tmp_path / "a.txt"
    b = tmp_path / "b.txt"
    a.write_text("1", encoding="utf-8")
    b.write_text("2", encoding="utf-8")
    assert bridge._native.mv(str(a), str(b), False)[0] == -5
