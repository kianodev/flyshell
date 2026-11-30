# src/flyshell/startup/__init__.py

from flyshell.startup.boot import launch, shutdown
from flyshell.startup.checks import (
    check_environment,
    check_metadata,
    check_modules,
    check_optional_features,
    check_registry,
    check_storage,
    run_preflight,
)

__all__ = [
    "check_environment",
    "check_metadata",
    "check_modules",
    "check_optional_features",
    "check_registry",
    "check_storage",
    "launch",
    "run_preflight",
    "shutdown",
]
