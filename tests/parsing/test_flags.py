# tests/parsing/test_flags.py

from flyshell.parsing import FlagParser, FlagSpec

import pytest


def test_flag_spec_stores_name_and_default_short():
    spec = FlagSpec(name="force")
    assert (spec.name, spec.short) == ("force", None)


def test_flag_parser_initialises_with_command_name():
    parser = FlagParser("rm")
    assert parser.command_name == "rm"


def test_flag_parser_defaults_to_non_plugin():
    parser = FlagParser("rm")
    assert parser.is_plugin is False


def test_add_flag_registers_long_only_flag():
    parser = FlagParser("rm").add_flag("recursive")
    assert parser.parse("--recursive target") == (["recursive"], "target")


def test_add_flag_registers_long_and_short_flag():
    parser = FlagParser("rm").add_flag("force", short="f")
    assert parser.parse("-f target") == (["force"], "target")


def test_add_flag_rejects_empty_name():
    with pytest.raises(ValueError, match="cannot be empty"):
        FlagParser("rm").add_flag("   ")


def test_add_flag_rejects_reserved_help_long_for_command():
    with pytest.raises(ValueError, match="reserved"):
        FlagParser("rm").add_flag("help")


def test_add_flag_rejects_reserved_help_short_for_command():
    with pytest.raises(ValueError, match="reserved"):
        FlagParser("rm").add_flag("hello", short="h")


def test_add_flag_allows_docs_flag_for_command():
    parser = FlagParser("rm").add_flag("docs", short="d")
    assert parser.parse("-d file.txt") == (["docs"], "file.txt")


def test_add_flag_rejects_reserved_docs_long_for_plugin():
    with pytest.raises(ValueError, match="reserved"):
        FlagParser("myplug", is_plugin=True).add_flag("docs")


def test_add_flag_rejects_reserved_docs_short_for_plugin():
    with pytest.raises(ValueError, match="reserved"):
        FlagParser("myplug", is_plugin=True).add_flag("debug", short="d")


def test_add_flag_rejects_duplicate_long_name():
    parser = FlagParser("rm").add_flag("force")
    with pytest.raises(ValueError, match="already registered"):
        parser.add_flag("force")


def test_add_flag_rejects_duplicate_short_name():
    parser = FlagParser("rm").add_flag("force", short="f")
    with pytest.raises(ValueError, match="already registered"):
        parser.add_flag("file", short="f")


def test_add_flag_rejects_multi_char_short_flag():
    with pytest.raises(ValueError, match="single character"):
        FlagParser("rm").add_flag("force", short="ff")


def test_add_flag_rejects_non_alpha_short_flag():
    with pytest.raises(ValueError, match="alphabetic character"):
        FlagParser("rm").add_flag("one", short="1")


def test_parse_returns_empty_flags_and_full_args_when_no_flags_present():
    parser = FlagParser("rm").add_flag("force", short="f")
    assert parser.parse("file1.txt file2.txt") == ([], "file1.txt file2.txt")


def test_parse_accepts_list_of_args():
    parser = FlagParser("rm").add_flag("force", short="f")
    assert parser.parse(["-f", "file.txt"]) == (["force"], "file.txt")


def test_parse_expands_chained_short_flags():
    parser = (
        FlagParser("rm").add_flag("recursive", short="r").add_flag("force", short="f")
    )
    assert parser.parse("-rf dir/") == (["recursive", "force"], "dir/")


def test_parse_ignores_duplicate_flags():
    parser = FlagParser("rm").add_flag("force", short="f")
    assert parser.parse("-f -ff --force file.txt") == (["force"], "file.txt")


def test_parse_stops_parsing_flags_after_double_dash():
    parser = FlagParser("rm").add_flag("force", short="f")
    assert parser.parse("-f -- --force -r") == (["force"], "--force -r")


def test_parse_preserves_single_dash_token_as_argument():
    parser = FlagParser("cat")
    assert parser.parse("-") == ([], "-")


def test_parse_handles_empty_input():
    parser = FlagParser("rm")
    assert parser.parse("") == ([], "")


def test_parse_rejects_unknown_long_flag_returns_none(capsys):
    parser = FlagParser("rm").add_flag("force", short="f")
    assert parser.parse("--bogus file.txt") is None


def test_parse_rejects_unknown_long_flag_writes_stderr(capsys):
    parser = FlagParser("rm").add_flag("force", short="f")
    parser.parse("--bogus file.txt")
    assert "Flag '--bogus' is not accepted by 'rm'" in capsys.readouterr().err


def test_parse_rejects_unknown_short_flag_in_chain(capsys):
    parser = FlagParser("rm").add_flag("recursive", short="r")
    parser.parse("-rz dir/")
    assert "Flag '-z' is not accepted by 'rm'" in capsys.readouterr().err
