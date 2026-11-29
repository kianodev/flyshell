# tests/builtin/test_fs.py

from flyshell import builtin


def test_fs_dispatches_version():
    code, msg = builtin.Fs().execute(["version"])
    assert code == 0
    assert "Flyshell Version" in msg


def test_fs_dispatches_licence():
    code, msg = builtin.Fs().execute(["licence"])
    assert code == 0
    assert "MIT Licence" in msg


def test_fs_dispatches_license_alias():
    code, msg = builtin.Fs().execute(["license"])
    assert code == 0
    assert "MIT Licence" in msg


def test_fs_unknown_subcommand():
    code, msg = builtin.Fs().execute(["unknown_cmd"])
    assert code == 1
    assert "Unknown subcommand" in msg


def test_fs_del_requires_target():
    code, msg = builtin.Fs().execute(["del"])
    assert code == 1
    assert "requires at least 1 argument" in msg
