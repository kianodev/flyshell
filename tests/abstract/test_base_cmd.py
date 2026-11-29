# tests/abstract/test_base_cmd.py

from flyshell import BaseCmd

import pytest


def test_base_cmd_aliases_are_copied_per_instance():
    class SampleCmd(BaseCmd):
        name = "sample"
        aliases = ["s"]

    cmd_a = SampleCmd()
    cmd_b = SampleCmd()
    cmd_a.aliases.append("extra")

    assert cmd_a.aliases == ["s", "extra"]
    assert cmd_b.aliases == ["s"]


def test_base_cmd_default_aliases_empty():
    cmd = BaseCmd()
    assert cmd.aliases == []


def test_base_cmd_execute_raises_not_implemented():
    class UnimplementedCmd(BaseCmd):
        name = "unimpl"

    with pytest.raises(NotImplementedError, match="UnimplementedCmd"):
        UnimplementedCmd().execute([])


def test_base_cmd_help_prints_all_metadata_with_and_without_prefix(capsys):
    class RichCmd(BaseCmd):
        name = "sub"
        description = "Do something useful"
        min_args = 2
        options = "<src> <dst>"
        aliases = ["s", "alias2"]

    cmd = RichCmd()
    cmd.help()
    out = capsys.readouterr().out
    assert "Command: sub" in out
    assert "Parent:" not in out
    assert "Aliases: s, alias2" in out
    assert "Description: Do something useful" in out
    assert "Required Arguments: 2" in out
    assert "Accepted Arguments: <src> <dst>" in out

    cmd.help(prefix="family")
    out_prefixed = capsys.readouterr().out
    assert "Command: family sub" in out_prefixed
    assert "Parent: Part of the 'family' family of commands" in out_prefixed
