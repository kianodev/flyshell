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


def test_base_cmd_default_header_and_footer_return_none():
    cmd = BaseCmd()
    assert (cmd.header([]), cmd.footer([])) == (None, None)


def test_base_cmd_render_frame_emits_header_and_footer_when_tty():
    class FramedCmd(BaseCmd):
        name = "framed"

        def header(self, args):
            return f"Header: {args[0]}"

        def footer(self, args):
            return f"Footer: {args[0]}"

    cmd = FramedCmd()
    assert cmd.render_frame(["target.txt"], is_tty=True) == (
        "Header: target.txt",
        "Footer: target.txt",
    )


def test_base_cmd_render_frame_supports_partial_framing_when_tty():
    class HeaderOnlyCmd(BaseCmd):
        name = "headonly"

        def header(self, args):
            return "Only Header"

    cmd = HeaderOnlyCmd()
    assert cmd.render_frame([], is_tty=True) == ("Only Header", None)


def test_base_cmd_render_frame_suppresses_both_when_not_tty():
    class FramedCmd(BaseCmd):
        name = "framed"

        def header(self, args):
            return "Header"

        def footer(self, args):
            return "Footer"

    cmd = FramedCmd()
    assert cmd.render_frame([], is_tty=False) == (None, None)


def test_base_cmd_render_frame_skips_calling_hooks_when_not_tty():
    called = []

    class SideEffectCmd(BaseCmd):
        name = "sideeffect"

        def header(self, args):
            called.append("header")
            return "Header"

        def footer(self, args):
            called.append("footer")
            return "Footer"

    SideEffectCmd().render_frame([], is_tty=False)
    assert called == []


def test_base_cmd_render_frame_default_command_returns_none_pair_when_tty():
    assert BaseCmd().render_frame([], is_tty=True) == (None, None)


def test_base_cmd_render_frame_handles_empty_args_safely():
    class SafeArgsCmd(BaseCmd):
        def header(self, args):
            return f"count={len(args)}"

    assert SafeArgsCmd().render_frame([], is_tty=True) == ("count=0", None)


def test_base_cmd_render_frame_preserves_empty_string_framing_when_tty():
    class BlankLineFrameCmd(BaseCmd):
        def header(self, args):
            return ""

        def footer(self, args):
            return ""

    assert BlankLineFrameCmd().render_frame([], is_tty=True) == ("", "")


def test_base_cmd_render_frame_requires_keyword_is_tty():
    cmd = BaseCmd()
    with pytest.raises(TypeError):
        cmd.render_frame([], True)
