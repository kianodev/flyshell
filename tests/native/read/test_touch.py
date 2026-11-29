# tests/native/read/test_touch.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge


def test_touch_creates_and_updates_file(tmp_path):
    target = tmp_path / "native_touch.txt"
    code, _ = bridge._native.touch(str(target))
    assert code == 0
    assert target.exists()
    target.write_text("existing", encoding="utf-8")
    exit_code, msg = native.Touch().execute([str(target)])
    assert exit_code == 0
    assert "touched successfully" in msg
    assert target.read_text(encoding="utf-8") == "existing"


def test_touch_missing_args_missing_parent_and_directory_errors(tmp_path):
    code_empty, msg_empty = native.Touch().execute([])
    assert code_empty == 1
    assert "Target file not specified" in msg_empty
    missing_parent = tmp_path / "no_such_dir" / "file.txt"
    assert bridge._native.touch(str(missing_parent))[0] == -1
    exit_code, msg = native.Touch().execute([str(tmp_path)])
    assert exit_code == 1
    assert "Target is a directory, not a file" in msg
