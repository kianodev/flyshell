# tests/conftest.py

from flyshell import FlyCtx, set_ctx

import pytest


@pytest.fixture(autouse=True)
def isolate_flyshell_storage(tmp_path_factory):
    app_dir = tmp_path_factory.mktemp("flyshell_app")
    ctx = FlyCtx(app_dir=app_dir)
    set_ctx(ctx)
    yield ctx
    ctx.reset()
