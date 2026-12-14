# tests/abstract/test_parent_cmd.py

from flyshell import BaseCmd, ParentCmd
from flyshell.descriptors import stdout


class _ChildEcho(BaseCmd):
    name = "say"
    description = "Repeat words"
    min_args = 1
    options = "<word...>"
    aliases = ["speak"]

    def execute(self, args):
        return (0, " ".join(args))


class _ChildPing(BaseCmd):
    name = "ping"
    description = "Health check"
    min_args = 0

    def execute(self, args):
        return (0, "pong")


class _ChildStream(BaseCmd):
    name = "stream"
    description = "Migrated int-returning subcommand"
    min_args = 0

    def execute(self, args):
        if args == ["fail"]:
            return 2
        stdout("streamed ok")
        return 0


class _DemoFamily(ParentCmd):
    name = "demo"
    description = "Demo parent command"

    def get_subcommands(self):
        return [_ChildEcho(), _ChildPing(), _ChildStream()]


def test_parent_cmd_default_get_subcommands_is_empty():
    assert ParentCmd().get_subcommands() == []


def test_parent_cmd_help_lists_unique_subcommands_with_aliases_and_options(capsys):
    parent = _DemoFamily()
    assert parent.execute([]) == 0

    out = capsys.readouterr().out
    assert "Command Family: demo" in out
    assert "Description: Demo parent command" in out
    assert "say (alias: speak) - Repeat words [args: <word...>]" in out
    assert "ping - Health check" in out
    assert out.count("Repeat words") == 1


def test_parent_cmd_top_level_help_flags(capsys):
    parent = _DemoFamily()
    for flag in ("-h", "--help"):
        assert parent.execute([flag]) == 0
        assert "Command Family: demo" in capsys.readouterr().out


def test_parent_cmd_unknown_subcommand_writes_stderr_and_returns_one(capsys):
    assert _DemoFamily().execute(["nope"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "Unknown subcommand 'nope' for 'demo'" in captured.err


def test_parent_cmd_subcommand_help_flag_delegates_with_prefix(capsys):
    assert _DemoFamily().execute(["speak", "--help"]) == 0
    out = capsys.readouterr().out
    assert "Command: demo say" in out
    assert "Parent: Part of the 'demo' family of commands" in out


def test_parent_cmd_enforces_subcommand_min_args_with_and_without_options(capsys):
    assert _DemoFamily().execute(["say"]) == 1
    captured = capsys.readouterr()
    assert captured.out == ""
    assert "'demo say' requires at least 1 argument(s)." in captured.err
    assert "Accepted arguments: <word...>" in captured.err

    class _NoOptMinArgChild(BaseCmd):
        name = "strict"
        min_args = 2

        def execute(self, args):
            return (0, "ok")

    class _StrictParent(ParentCmd):
        name = "sp"

        def get_subcommands(self):
            return [_NoOptMinArgChild()]

    assert _StrictParent().execute(["strict", "one"]) == 1
    err2 = capsys.readouterr().err
    assert "'sp strict' requires at least 2 argument(s)." in err2
    assert "Accepted arguments:" not in err2


def test_parent_cmd_dispatches_mixed_tuple_and_int_subcommands(capsys):
    parent = _DemoFamily()
    assert parent.execute(["say", "hello", "world"]) == (0, "hello world")
    assert parent.execute(["SPEAK", "hi"]) == (0, "hi")
    assert parent.execute(["ping"]) == (0, "pong")

    assert parent.execute(["stream"]) == 0
    assert capsys.readouterr().out == "streamed ok\n"
    assert parent.execute(["stream", "fail"]) == 2
