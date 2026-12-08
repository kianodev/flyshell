# src/flyshell/startup/boot.py

from flyshell import accounts, core, data, pkgm
from flyshell.descriptors import stdout


def launch() -> None:
    stdout("Flyshell will now boot.")
    pkgm.scan_plugins()
    pkgm.check_plugin_api_keys()
    pkgm.check_all_plugin_dependencies()
    if accounts.login_flow():
        core.boot()
    else:
        stdout("\nShutting down...\n")


def shutdown() -> None:
    pkgm.unload_plugins()
    data.dump_all_caches()
