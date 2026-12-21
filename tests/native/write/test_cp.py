# tests/native/write/test_cp.py

from flyshell import native
from flyshell.descriptors import confirm
from flyshell.native import diskops_bridge as bridge


def test_cp_file_and_into_existing_directory(tmp_path, capsys):
    src_file = tmp_path / "src.txt"
    src_file.write_text("hello copy", encoding="utf-8")
    dst_file = tmp_path / "dst.txt"
    exit_code = native.Copy().execute([str(src_file), str(dst_file)])
    assert exit_code == 0
    assert "Copied file" in capsys.readouterr().out
    assert dst_file.read_text(encoding="utf-8") == "hello copy"
    dest_dir = tmp_path / "dest_dir"
    dest_dir.mkdir()
    exit_code2 = native.Copy().execute([str(src_file), str(dest_dir)])
    assert exit_code2 == 0
    assert (dest_dir / "src.txt").read_text(encoding="utf-8") == "hello copy"


def test_cp_interactive_overwrite_prompts_and_force(tmp_path, monkeypatch, capsys):
    src_file = tmp_path / "src.txt"
    src_file.write_text("updated payload", encoding="utf-8")
    dst_file = tmp_path / "dst.txt"
    dst_file.write_text("old payload", encoding="utf-8")
    monkeypatch.setattr("builtins.input", lambda _: "n")
    code_cancel = native.Copy().execute([str(src_file), str(dst_file)])
    assert code_cancel == 0
    assert "Operation cancelled" in capsys.readouterr().out
    assert dst_file.read_text(encoding="utf-8") == "old payload"

    def raise_eof(_):
        raise EOFError()

    monkeypatch.setattr("builtins.input", raise_eof)
    code_eof = native.Copy().execute([str(src_file), str(dst_file)])
    assert code_eof == 0
    assert "Operation cancelled" in capsys.readouterr().out

    confirm.bind("y\n")
    code_nontty = native.Copy().execute([str(src_file), str(dst_file)])
    assert code_nontty == 1
    assert "non-TTY stream" in capsys.readouterr().err

    exit_code = native.Copy().execute(["-f", str(src_file), str(dst_file)])
    assert exit_code == 0
    assert dst_file.read_text(encoding="utf-8") == "updated payload"


def test_cp_directory_recursive(tmp_path, capsys):
    src_dir = tmp_path / "tree_src"
    (src_dir / "nested").mkdir(parents=True)
    (src_dir / "nested" / "leaf.txt").write_text("leaf", encoding="utf-8")
    dst_dir = tmp_path / "tree_dst"
    exit_code = native.Copy().execute([str(src_dir), str(dst_dir)])
    assert exit_code == 0
    assert "Copied directory" in capsys.readouterr().out
    assert (dst_dir / "nested" / "leaf.txt").read_text(encoding="utf-8") == "leaf"


def test_cp_error_cases(tmp_path, capsys):
    code_args = native.Copy().execute(["-f", "only_one"])
    assert code_args == 1
    assert "requires both a source and destination path" in capsys.readouterr().err
    exit_code = native.Copy().execute(
        [str(tmp_path / "missing.txt"), str(tmp_path / "out.txt")]
    )
    assert exit_code == 1
    assert "not found" in capsys.readouterr().err
    f1 = tmp_path / "same.txt"
    f2 = tmp_path / "other.txt"
    f1.write_text("abc", encoding="utf-8")
    f2.write_text("def", encoding="utf-8")
    assert bridge._native.cp(str(f1), str(f1), True)[0] == -7
    assert bridge._native.cp(str(f1), str(f2), False)[0] == -5
