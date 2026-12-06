# tests/test_constants.py

from flyshell import constants as c


def test_version_and_supported_platforms():
    assert isinstance(c.VERSION, str)
    assert c.VERSION in c.VERFULL
    assert isinstance(c.BUILD, int)
    assert {"Windows", "Darwin", "Linux"} <= c.SUPPORTED_OS
    assert c.SUPPORTED_PYTHON == (3, 11)  # From 3.10 as of v1.8.0a-b320
    assert len(c.GREETINGS) > 0
