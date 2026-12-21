# tests/native/read/test_cat.py

from flyshell import native
from flyshell.native import diskops_bridge as bridge


def test_cat_reads_raw_and_formatted_output(tmp_path, capsys):
    file_path = tmp_path / "native_cat.txt"
    file_path.write_text("alpha\nbeta\ngamma\ndelta\n", encoding="utf-8", newline="\n")
    code, raw_content = bridge._native.cat(str(file_path))
    assert code == 0
    assert raw_content == "alpha\nbeta\ngamma\ndelta\n"
    exit_code = native.Cat().execute([str(file_path)])
    assert exit_code == 0
    out = capsys.readouterr().out
    assert "Displaying contents of file 'native_cat.txt' (4/4 lines)" in out
    assert "alpha" in out and "delta" in out


def test_cat_formats_line_numbers_and_limit(tmp_path, capsys):
    file_path = tmp_path / "native_cat.txt"
    file_path.write_text("alpha\nbeta\ngamma\ndelta\n", encoding="utf-8")
    exit_code = native.Cat().execute(["-n", "--limit", "2", str(file_path)])
    assert exit_code == 0
    out = capsys.readouterr().out
    assert "(2/4 lines)" in out
    assert "   1 | alpha" in out
    assert "   2 | beta" in out
    assert "gamma" not in out


def test_cat_flag_and_argument_validation(capsys):
    code = native.Cat().execute(["-l", "not_int", "file.txt"])
    assert code == 1
    assert "requires a positive integer limit" in capsys.readouterr().err
    code2 = native.Cat().execute(["--limit"])
    assert code2 == 1
    assert "requires a positive integer limit" in capsys.readouterr().err
    code3 = native.Cat().execute(["-n"])
    assert code3 == 1
    assert "Target file not specified" in capsys.readouterr().err


def test_cat_missing_and_empty_file_errors(tmp_path, capsys):
    exit_code = native.Cat().execute([str(tmp_path / "missing.txt")])
    assert exit_code == 1
    assert "File or path not found" in capsys.readouterr().err
    empty_file = tmp_path / "empty.txt"
    empty_file.write_text("", encoding="utf-8")
    assert bridge._native.cat(str(empty_file))[0] == -8
    exit_code2 = native.Cat().execute([str(empty_file)])
    assert exit_code2 == 1
    assert "Target file is empty" in capsys.readouterr().err


def test_cat_unicode_file(tmp_path):
    unicode_file = tmp_path / "café_🚀.txt"
    unicode_file.write_text("héllo 🌍\n", encoding="utf-8", newline="\n")
    code, content = bridge._native.cat(str(unicode_file))
    assert code == 0
    assert content == "héllo 🌍\n"
