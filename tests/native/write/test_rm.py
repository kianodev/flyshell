# tests/native/write/test_rm.py

from flyshell import native
from flyshell.descriptors import confirm
from flyshell.native import diskops_bridge as bridge
from flyshell.native import diskops_guard as guard


def test_rm_file_with_force_and_interactive_confirmation(tmp_path, monkeypatch, capsys):
    f1 = tmp_path / "cancel_me.txt"
    f1.write_text("keep", encoding="utf-8")
    monkeypatch.setattr("builtins.input", lambda _: "n")
    code_cancel = native.Rm().execute([str(f1)])
    assert code_cancel == 0
    assert "Operation cancelled" in capsys.readouterr().out
    assert f1.exists()

    def raise_eof(_):
        raise EOFError()

    monkeypatch.setattr("builtins.input", raise_eof)
    code_eof = native.Rm().execute([str(f1)])
    assert code_eof == 0
    assert "Operation cancelled" in capsys.readouterr().out

    confirm.bind("y\n")
    code_nontty = native.Rm().execute([str(f1)])
    assert code_nontty == 1
    assert "non-TTY stream" in capsys.readouterr().err

    confirm.bind(None)
    monkeypatch.setattr("builtins.input", lambda _: "y")
    code_yes = native.Rm().execute([str(f1)])
    assert code_yes == 0
    assert "Deleted file" in capsys.readouterr().out
    assert not f1.exists()


def test_rm_directory_requires_recursive_and_deletes_tree(tmp_path, capsys):
    target_dir = tmp_path / "sub_tree"
    (target_dir / "nested").mkdir(parents=True)
    (target_dir / "nested" / "file.txt").write_text("x", encoding="utf-8")
    exit_code = native.Rm().execute(["-f", str(target_dir)])
    assert exit_code == 1
    assert "is a directory" in capsys.readouterr().err
    assert target_dir.exists()
    assert bridge._native.rm(str(target_dir), False)[0] == -3
    exit_code2 = native.Rm().execute(["-f", "-r", str(target_dir)])
    assert exit_code2 == 0
    assert "Deleted directory" in capsys.readouterr().out
    assert not target_dir.exists()


def test_rm_missing_args_missing_target_and_guard(tmp_path, monkeypatch, capsys):
    code_empty = native.Rm().execute(["-f", "-r"])
    assert code_empty == 1
    assert "No target file or directory specified" in capsys.readouterr().err
    code_miss = native.Rm().execute(["-f", str(tmp_path / "missing.txt")])
    assert code_miss == 1
    assert "not found" in capsys.readouterr().err
    protected = tmp_path / "protected.txt"
    protected.write_text("x", encoding="utf-8")
    monkeypatch.setattr(
        guard,
        "validate_delete_target",
        lambda path, raw: (1, "Blocked delete"),
    )
    code_guard = native.Rm().execute(["-f", str(protected)])
    assert code_guard == 1
    assert "Blocked delete" in capsys.readouterr().err
