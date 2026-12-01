# Flyshell Project Structure

> Documentation last updated: v1.6.10

This document provides a comprehensive view of the entire Flyshell repository tree, including development workflows, documentation, source packages, tests, and configuration assets.

## Architectural Layout

Below is the full architectural diagram for Flyshell:

```
flyshell/
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── publish.yml
├── c_src/
│   └── diskops/
│       ├── posix/
│       │   ├── cat.c
│       │   ├── cp.c
│       │   ├── dir.c
│       │   ├── mkdir.c
│       │   ├── mv.c
│       │   ├── rename.c
│       │   ├── rm.c
│       │   ├── rmdir.c
│       │   └── touch.c
│       ├── shared/
│       │   ├── dir_types.c
│       │   ├── dir_types.h
│       │   ├── native_errors.h
│       │   └── win32_utf.h
│       ├── win32/
│       │   ├── cat.c
│       │   ├── cp.c
│       │   ├── dir.c
│       │   ├── mkdir.c
│       │   ├── mv.c
│       │   ├── rename.c
│       │   ├── rm.c
│       │   ├── rmdir.c
│       │   └── touch.c
│       └── diskops.c
├── docs/
│   ├── release_notes/
│   │   ├── v1.0_release_notes.md
│   │   ├── v1.1_release_notes.md
│   │   ├── v1.2_release_notes.md
│   │   ├── v1.3_release_notes.md
│   │   ├── v1.4_release_notes.md
│   │   ├── v1.5_release_notes.md
│   │   └── v1.6_release_notes.md
│   ├── CHANGELOG.md
│   └── project_structure.md
├── src/
│   └── flyshell/
│       ├── abstract/
│       │   ├── __init__.py
│       │   ├── base_cmd.py
│       │   ├── base_plugin.py
│       │   └── parent_cmd.py
│       ├── accounts/
│       │   ├── __init__.py
│       │   └── auth.py
│       ├── bin/
│       │   └── __init__.py
│       ├── builtin/
│       │   ├── __init__.py
│       │   ├── fs.py
│       │   ├── lifecycle.py
│       │   ├── pkg.py
│       │   ├── system.py
│       │   └── utils.py
│       ├── core/
│       │   ├── __init__.py
│       │   ├── console.py
│       │   ├── dispatcher.py
│       │   ├── parser.py
│       │   └── registry.py
│       ├── data/
│       │   ├── __init__.py
│       │   ├── auth.py
│       │   ├── cache.py
│       │   ├── config.py
│       │   ├── db_manager.py
│       │   ├── env.py
│       │   ├── history.py
│       │   └── plugins.py
│       ├── misc/
│       │   ├── __init__.py
│       │   └── seasonal.py
│       ├── native/
│       │   ├── legacy/
│       │   │   ├── __init__.py
│       │   │   └── diskops.py
│       │   ├── __init__.py
│       │   ├── diskops_bridge.py
│       │   ├── diskops_guard.py
│       │   ├── diskops_read.py
│       │   └── diskops_write.py
│       ├── pkgm/
│       │   ├── __init__.py
│       │   ├── inspection.py
│       │   ├── keys.py
│       │   └── loader.py
│       ├── startup/
│       │   ├── __init__.py
│       │   ├── boot.py
│       │   └── checks.py
│       ├── __init__.py
│       ├── constants.py
│       └── main.py
├── tests/
│   ├── abstract/
│   │   ├── test_base_cmd.py
│   │   ├── test_base_plugin.py
│   │   └── test_parent_cmd.py
│   ├── accounts/
│   │   └── test_accauth.py
│   ├── builtin/
│   │   ├── test_fs.py
│   │   ├── test_lifecycle.py
│   │   ├── test_pkg.py
│   │   ├── test_system.py
│   │   └── test_utils.py
│   ├── core/
│   │   ├── test_console.py
│   │   ├── test_dispatcher.py
│   │   ├── test_parser.py
│   │   └── test_registry.py
│   ├── data/
│   │   ├── test_auth.py
│   │   ├── test_cache.py
│   │   ├── test_config.py
│   │   ├── test_db_manager.py
│   │   ├── test_env.py
│   │   ├── test_history.py
│   │   └── test_plugins.py
│   ├── misc/
│   │   └── test_seasonal.py
│   ├── native/
│   │   ├── legacy/
│   │   │   ├── test_diskops_lgc_read.py
│   │   │   └── test_diskops_lgc_write.py
│   │   ├── read/
│   │   │   ├── test_cat.py
│   │   │   ├── test_dir.py
│   │   │   ├── test_mkdir.py
│   │   │   └── test_touch.py
│   │   ├── write/
│   │   │   ├── test_cp.py
│   │   │   ├── test_mv.py
│   │   │   ├── test_rename.py
│   │   │   ├── test_rm.py
│   │   │   └── test_rmdir.py
│   │   ├── test_diskops_bridge.py
│   │   └── test_diskops_guard.py
│   ├── pkgm/
│   │   ├── test_inspection.py
│   │   ├── test_keys.py
│   │   └── test_loader.py
│   ├── startup/
│   │   ├── test_boot.py
│   │   └── test_checks.py
│   ├── conftest.py
│   ├── test_constants.py
│   ├── test_init.py
│   └── test_main.py
├── .clang-format
├── .clang-tidy
├── .flake8
├── .gitignore
├── LICENSE
├── MANIFEST.in
├── README.md
├── pyproject.toml
└── setup.py
```

## Directory Breakdown

* .github/: Automation pipelines and GitHub Actions workflows.
* c_src/diskops: C-extension of diskops operations (these are compiled automatically on PyPI installations).
* docs/: Developer documentation, release notes per minor version milestone, changelogs, and workspace layout records.
* src/flyshell/: Executable package root containing command abstractions, built-in utilities, and runtime core engines.
* tests/: Pytest test suite covering command logic, plugin lifecycle, security checks, and platform stability.
* Root Files: Project metadata, static analysis rules (.flake8), version control ignores (.gitignore), licensing, and packaging build configuration (pyproject.toml / setup.py).