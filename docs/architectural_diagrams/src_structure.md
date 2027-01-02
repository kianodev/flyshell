# Source Directory Structure

> Documentation last updated: v1.9.5

This document shows the directory structure of the `src/` directory.

## Structure of `src/`

```
src/
└── flyshell/
    ├── abstract/
    │   ├── __init__.py
    │   ├── base_cmd.py
    │   ├── base_descriptor.py
    │   ├── base_plugin.py
    │   └── parent_cmd.py
    ├── accounts/
    │   ├── __init__.py
    │   └── auth.py
    ├── bin/
    │   └── __init__.py
    ├── builtin/
    │   ├── __init__.py
    │   ├── db.py
    │   ├── fs.py
    │   ├── lifecycle.py
    │   ├── pkg.py
    │   ├── system.py
    │   └── utils.py
    ├── core/
    │   ├── __init__.py
    │   ├── console.py
    │   ├── dispatcher.py
    │   ├── parser.py
    │   └── registry.py
    ├── data/
    │   ├── __init__.py
    │   ├── auth.py
    │   ├── cache.py
    │   ├── config.py
    │   ├── db_manager.py
    │   ├── env.py
    │   ├── history.py
    │   └── plugins.py
    ├── descriptors/
    │   ├── __init__.py
    │   ├── confirm.py
    │   ├── output.py
    │   ├── stderr.py
    │   ├── stdin.py
    │   └── stdout.py
    ├── misc/
    │   ├── __init__.py
    │   └── seasonal.py
    ├── native/
    │   ├── legacy/
    │   │   ├── __init__.py
    │   │   └── diskops.py
    │   ├── __init__.py
    │   ├── diskops_bridge.py
    │   ├── diskops_guard.py
    │   ├── diskops_read.py
    │   └── diskops_write.py
    ├── parsing/
    │   ├── __init__.py
    │   ├── flags.py
    │   └── format.py
    ├── pkgm/
    │   ├── __init__.py
    │   ├── inspection.py
    │   ├── keys.py
    │   └── loader.py
    ├── startup/
    │   ├── __init__.py
    │   ├── boot.py
    │   └── checks.py
    ├── __init__.py
    ├── constants.py
    ├── context.py
    └── main.py
```
