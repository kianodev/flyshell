# tests/abstract/test_base_descriptor.py

from flyshell import BaseDescriptor

import pytest


def test_base_descriptor_starts_open():
    desc = BaseDescriptor()
    assert desc.closed is False


def test_base_descriptor_close_marks_closed():
    desc = BaseDescriptor()
    desc.close()
    assert desc.closed is True


def test_base_descriptor_default_metadata():
    desc = BaseDescriptor()
    assert (desc.fd, desc.name, desc.mode) == (-1, "", "")


def test_base_descriptor_default_isatty_is_false():
    desc = BaseDescriptor()
    assert desc.isatty() is False


def test_base_descriptor_unimplemented_call_raises_not_implemented():
    class UnimplementedDescriptor(BaseDescriptor):
        pass

    with pytest.raises(NotImplementedError, match="UnimplementedDescriptor"):
        UnimplementedDescriptor()()


def test_base_descriptor_ensure_open_raises_when_closed():
    desc = BaseDescriptor()
    desc.name = "custom"
    desc.close()
    with pytest.raises(ValueError, match="closed descriptor 'custom'"):
        desc._ensure_open()


def test_base_descriptor_ensure_open_uses_fd_fallback_label_when_unnamed():
    desc = BaseDescriptor()
    desc.fd = 9
    desc.close()
    with pytest.raises(ValueError, match="closed descriptor 'fd 9'"):
        desc._ensure_open()


def test_base_descriptor_close_is_idempotent():
    desc = BaseDescriptor()
    desc.close()
    desc.close()
    assert desc.closed is True


def test_base_descriptor_closed_property_is_read_only():
    desc = BaseDescriptor()
    with pytest.raises(AttributeError):
        desc.closed = True
