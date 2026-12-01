# src/flyshell/startup/boot.py

from flyshell import accounts, core, data, pkgm


def launch() -> None:
    print("Flyshell will now boot.")
    pkgm.scan_plugins()
    pkgm.check_plugin_api_keys()
    pkgm.check_all_plugin_dependencies()
    if accounts.login_flow():
        core.boot()
    else:
        print("\nShutting down...\n")


def shutdown() -> None:
    pkgm.unload_plugins()
    data.dump_all_caches()
