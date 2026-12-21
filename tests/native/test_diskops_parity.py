# tests/native/test_diskops_parity.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge

import pytest


@pytest.fixture(params=[True, False], ids=["native", "legacy"])
def backend_mode(request, monkeypatch):
    use_native = request.param
    if use_native and not bridge.has_native_support():
        pytest.skip("Native C extension not compiled in this environment")
    monkeypatch.setattr(bridge, "has_native_support", lambda: use_native)
    return use_native


def test_parity_read_commands_success_and_errors(tmp_path, backend_mode):
    # touch & cat
    note = tmp_path / "note.txt"
    assert native.Touch().execute([str(note)]) == (
        0,
        f"\nSUCCESS! File '{note}' touched successfully.\n",
    )
    code_empty, msg_empty = native.Cat().execute([str(note)])
    assert code_empty == 1
    assert f"Target file is empty for '{note}'" in msg_empty

    note.write_text("first\nsecond\n", encoding="utf-8")
    code_cat, msg_cat = native.Cat().execute(["-n", str(note)])
    assert code_cat == 0
    assert "   1 | first" in msg_cat
    assert "   2 | second" in msg_cat

    # mkdir & dir
    nested = tmp_path / "a" / "b"
    code_parent, msg_parent = native.MkDir().execute([str(nested)])
    assert code_parent == 1
    assert "Parent directory does not exist" in msg_parent

    assert native.MkDir().execute(["-p", str(nested)]) == (
        0,
        f"\nSUCCESS! Created directory '{nested}'\n",
    )
    code_exists, msg_exists = native.MkDir().execute([str(nested)])
    assert code_exists == 1
    assert f"Item already exists for '{nested}'" in msg_exists

    code_dir, msg_dir = native.Dir().execute([str(tmp_path)])
    assert code_dir == 0
    assert "[DIR] a/" in msg_dir
    assert "[FILE] note.txt" in msg_dir
    code_not_dir, msg_not_dir = native.Dir().execute([str(note)])
    assert code_not_dir == 1
    assert f"Target is not a directory for '{note}'" in msg_not_dir


def test_parity_write_commands_success_and_errors(tmp_path, backend_mode):
    src = tmp_path / "src.txt"
    src.write_text("payload", encoding="utf-8")
    copied = tmp_path / "copied.txt"

    # cp
    assert native.Copy().execute([str(src), str(copied)]) == (
        0,
        f"\nSUCCESS! Copied file 'src.txt' -> '{copied}'\n",
    )
    assert copied.read_text(encoding="utf-8") == "payload"

    # mv
    moved = tmp_path / "moved.txt"
    assert native.Move().execute([str(copied), str(moved)]) == (
        0,
        f"\nSUCCESS! Moved 'copied.txt' -> '{moved}'\n",
    )
    assert not copied.exists()
    assert moved.read_text(encoding="utf-8") == "payload"

    # rename
    renamed = tmp_path / "renamed.txt"
    assert native.Rename().execute([str(moved), "renamed.txt"]) == (
        0,
        "\nSUCCESS! Renamed 'moved.txt' -> 'renamed.txt'\n",
    )
    assert renamed.exists()

    # rm & rmdir
    folder = tmp_path / "box"
    folder.mkdir()
    inner = folder / "inside.txt"
    inner.write_text("x", encoding="utf-8")

    assert native.Rm().execute(["-f", str(folder)])[0] == 1
    code_non_empty, msg_non_empty = native.RmDir().execute([str(folder)])
    assert code_non_empty == 1
    assert f"Directory '{folder}' is not empty" in msg_non_empty

    assert native.Rm().execute(["-f", str(inner)]) == (
        0,
        f"\nSUCCESS! Deleted file '{inner}'\n",
    )
    assert native.RmDir().execute([str(folder)]) == (
        0,
        f"\nSUCCESS! Removed directory '{folder}'\n",
    )
    assert not folder.exists()
