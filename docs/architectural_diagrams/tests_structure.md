# Tests Directory Structure

> Documentation last updated: v1.9.5

This document shows the directory structure of the test suite directories.

## Structure of Tests

```
flyshell/
└── tests/
    ├── abstract/
    │   ├── base_plugin/
    │   │   ├── test_base_plugin.py
    │   │   ├── test_base_plugin_confirm_hook.py
    │   │   ├── test_base_plugin_stderr_hook.py
    │   │   ├── test_base_plugin_stdin_hook.py
    │   │   └── test_base_plugin_stdout_hook.py
    │   ├── test_base_cmd.py
    │   ├── test_base_descriptor.py
    │   └── test_parent_cmd.py
    ├── accounts/
    │   └── test_auth.py
    ├── builtin/
    │   ├── db/
    │   │   ├── test_db_clear.py
    │   │   ├── test_db_core.py
    │   │   └── test_db_del.py
    │   ├── fs/
    │   │   ├── test_fs_core.py
    │   │   └── test_fs_runtime.py
    │   ├── lifecycle/
    │   │   ├── test_kill.py
    │   │   ├── test_reboot.py
    │   │   └── test_sleep.py
    │   ├── pkg/
    │   │   ├── test_pkg_api.py
    │   │   └── test_pkg_core.py
    │   ├── system/
    │   │   ├── test_cd.py
    │   │   ├── test_open.py
    │   │   └── test_sysexe.py
    │   └── utils/
    │       ├── test_clear_echo.py
    │       └── test_history.py
    ├── core/
    │   ├── dispatcher/
    │   │   ├── test_dispatcher_cmds.py
    │   │   ├── test_dispatcher_line.py
    │   │   └── test_dispatcher_plugins.py
    │   ├── test_console.py
    │   ├── test_parser.py
    │   └── test_registry.py
    ├── data/
    │   ├── cache/
    │   │   ├── test_cache_core.py
    │   │   ├── test_cache_dump.py
    │   │   └── test_cache_plugins_auth.py
    │   ├── test_auth_db.py
    │   ├── test_config.py
    │   ├── test_db_manager.py
    │   ├── test_env.py
    │   ├── test_history_db.py
    │   └── test_plugins.py
    ├── descriptors/
    │   ├── confirm/
    │   │   ├── test_confirm_lifecycle.py
    │   │   ├── test_confirm_prompt.py
    │   │   └── test_confirm_tty.py
    │   ├── output/
    │   │   ├── test_output_io.py
    │   │   ├── test_output_lifecycle.py
    │   │   └── test_output_routing.py
    │   ├── stderr/
    │   │   ├── test_stderr_levels.py
    │   │   ├── test_stderr_proxy.py
    │   │   └── test_stderr_stream.py
    │   ├── stdin/
    │   │   ├── test_stdin_buffered.py
    │   │   ├── test_stdin_lifecycle.py
    │   │   └── test_stdin_tty.py
    │   └── stdout/
    │       ├── test_stdout_proxy.py
    │       └── test_stdout_stream.py
    ├── misc/
    │   └── test_seasonal.py
    ├── native/
    │   ├── legacy/
    │   │   ├── read/
    │   │   │   ├── test_lgc_cat.py
    │   │   │   ├── test_lgc_dir.py
    │   │   │   ├── test_lgc_mkdir.py
    │   │   │   └── test_lgc_touch.py
    │   │   └── write/
    │   │       ├── test_lgc_cp.py
    │   │       ├── test_lgc_mv.py
    │   │       ├── test_lgc_rename.py
    │   │       ├── test_lgc_rm.py
    │   │       └── test_lgc_rmdir.py
    │   ├── read/
    │   │   ├── test_cat.py
    │   │   ├── test_dir.py
    │   │   ├── test_mkdir.py
    │   │   └── test_touch.py
    │   ├── write/
    │   │   ├── test_cp.py
    │   │   ├── test_mv.py
    │   │   ├── test_rename.py
    │   │   ├── test_rm.py
    │   │   └── test_rmdir.py
    │   ├── test_diskops_bridge.py
    │   └── test_diskops_guard.py
    ├── parsing/
    │   └── test_flags.py
    ├── pkgm/
    │   ├── keys/
    │   │   ├── test_keys_formatting.py
    │   │   ├── test_keys_lookup.py
    │   │   └── test_keys_mutation.py
    │   ├── loader/
    │   │   ├── test_loader_collisions.py
    │   │   ├── test_loader_ctx_unload.py
    │   │   └── test_loader_discovery.py
    │   └── test_inspection.py
    ├── startup/
    │   ├── checks/
    │   │   ├── test_checks_core.py
    │   │   ├── test_checks_opt.py
    │   │   └── test_preflight.py
    │   └── test_boot.py
    ├── conftest.py
    ├── test_constants.py
    ├── test_context.py
    ├── test_init.py
    └── test_main.py
```
