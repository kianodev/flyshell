# tests/data/test_env.py

from flyshell import constants as c
from flyshell import data

import pytest


@pytest.fixture
def env_file():
    return c.ENV_PATH


def test_read_env_file_ignores_comments_and_malformed_lines(env_file):
    env_file.write_text(
        "# Comments should be ignored\n"
        "sample_api_token=secret_123\n"
        "invalid_line_without_equals\n",
        encoding="utf-8",
    )
    assert data.read_env_file() == {"sample_api_token": "secret_123"}


def test_read_env_file_strips_quotes_from_values(env_file):
    env_file.write_text('sample_secondary_key="another_val"\n', encoding="utf-8")
    assert data.read_env_file() == {"sample_secondary_key": "another_val"}
