# tests/abstract/test_parent_cmd.py

from flyshell import BaseCmd, ParentCmd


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


class _DemoFamily(ParentCmd):
    name = "demo"
    description = "Demo parent command"

    def get_subcommands(self):
        return [_ChildEcho(), _ChildPing()]


def test_parent_cmd_default_get_subcommands_is_empty():
    assert ParentCmd().get_subcommands() == []


def test_parent_cmd_help_lists_unique_subcommands_with_aliases_and_options(capsys):
    parent = _DemoFamily()
    code, msg = parent.execute([])
    assert code == 0
    assert msg == ""

    out = capsys.readouterr().out
    assert "Command Family: demo" in out
    assert "Description: Demo parent command" in out
    assert "say (alias: speak) - Repeat words [args: <word...>]" in out
    assert "ping - Health check" in out
    assert out.count("Repeat words") == 1


def test_parent_cmd_top_level_help_flags(capsys):
    parent = _DemoFamily()
    for flag in ("-h", "--help"):
        code, _ = parent.execute([flag])
        assert code == 0
        assert "Command Family: demo" in capsys.readouterr().out


def test_parent_cmd_unknown_subcommand_returns_error():
    code, msg = _DemoFamily().execute(["nope"])
    assert code == 1
    assert "Unknown subcommand 'nope' for 'demo'" in msg


def test_parent_cmd_subcommand_help_flag_delegates_with_prefix(capsys):
    code, msg = _DemoFamily().execute(["speak", "--help"])
    assert code == 0
    assert msg == ""
    out = capsys.readouterr().out
    assert "Command: demo say" in out
    assert "Parent: Part of the 'demo' family of commands" in out


def test_parent_cmd_enforces_subcommand_min_args_with_and_without_options():
    code, msg = _DemoFamily().execute(["say"])
    assert code == 1
    assert "'demo say' requires at least 1 argument(s)." in msg
    assert "Accepted arguments: <word...>" in msg

    class _NoOptMinArgChild(BaseCmd):
        name = "strict"
        min_args = 2

        def execute(self, args):
            return (0, "ok")

    class _StrictParent(ParentCmd):
        name = "sp"

        def get_subcommands(self):
            return [_NoOptMinArgChild()]

    code2, msg2 = _StrictParent().execute(["strict", "one"])
    assert code2 == 1
    assert "'sp strict' requires at least 2 argument(s)." in msg2
    assert "Accepted arguments:" not in msg2


def test_parent_cmd_dispatches_to_subcommand_and_alias():
    parent = _DemoFamily()
    assert parent.execute(["say", "hello", "world"]) == (0, "hello world")
    assert parent.execute(["SPEAK", "hi"]) == (0, "hi")
    assert parent.execute(["ping"]) == (0, "pong")
