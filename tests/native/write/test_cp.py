# tests/native/write/test_cp.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge


def test_cp_file_and_into_existing_directory(tmp_path):
    src_file = tmp_path / "src.txt"
    src_file.write_text("hello copy", encoding="utf-8")
    dst_file = tmp_path / "dst.txt"
    exit_code, msg = native.Copy().execute([str(src_file), str(dst_file)])
    assert exit_code == 0
    assert "Copied file" in msg
    assert dst_file.read_text(encoding="utf-8") == "hello copy"
    dest_dir = tmp_path / "dest_dir"
    dest_dir.mkdir()
    exit_code2, _ = native.Copy().execute([str(src_file), str(dest_dir)])
    assert exit_code2 == 0
    assert (dest_dir / "src.txt").read_text(encoding="utf-8") == "hello copy"


def test_cp_interactive_overwrite_prompts_and_force(tmp_path, monkeypatch):
    src_file = tmp_path / "src.txt"
    src_file.write_text("updated payload", encoding="utf-8")
    dst_file = tmp_path / "dst.txt"
    dst_file.write_text("old payload", encoding="utf-8")
    monkeypatch.setattr("builtins.input", lambda _: "n")
    code_cancel, msg_cancel = native.Copy().execute([str(src_file), str(dst_file)])
    assert code_cancel == 0
    assert "Operation cancelled" in msg_cancel
    assert dst_file.read_text(encoding="utf-8") == "old payload"

    def raise_eof(_):
        raise EOFError()

    monkeypatch.setattr("builtins.input", raise_eof)
    code_eof, msg_eof = native.Copy().execute([str(src_file), str(dst_file)])
    assert code_eof == 1
    assert "Copy cancelled by user" in msg_eof
    exit_code, _ = native.Copy().execute(["-f", str(src_file), str(dst_file)])
    assert exit_code == 0
    assert dst_file.read_text(encoding="utf-8") == "updated payload"


def test_cp_directory_recursive(tmp_path):
    src_dir = tmp_path / "tree_src"
    (src_dir / "nested").mkdir(parents=True)
    (src_dir / "nested" / "leaf.txt").write_text("leaf", encoding="utf-8")
    dst_dir = tmp_path / "tree_dst"
    exit_code, msg = native.Copy().execute([str(src_dir), str(dst_dir)])
    assert exit_code == 0
    assert "Copied directory" in msg
    assert (dst_dir / "nested" / "leaf.txt").read_text(encoding="utf-8") == "leaf"


def test_cp_error_cases(tmp_path):
    code_args, msg_args = native.Copy().execute(["-f", "only_one"])
    assert code_args == 1
    assert "requires both a source and destination path" in msg_args
    exit_code, msg = native.Copy().execute(
        [str(tmp_path / "missing.txt"), str(tmp_path / "out.txt")]
    )
    assert exit_code == 1
    assert "not found" in msg
    f1 = tmp_path / "same.txt"
    f2 = tmp_path / "other.txt"
    f1.write_text("abc", encoding="utf-8")
    f2.write_text("def", encoding="utf-8")
    assert bridge._native.cp(str(f1), str(f1), True)[0] == -7
    assert bridge._native.cp(str(f1), str(f2), False)[0] == -5
