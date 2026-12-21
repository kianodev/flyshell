# Flyshell Changelog

> Documentation last updated: v1.9.0

##  Release Notes

The below section details all releases since v1.0.0 (12 October 2026).

### Flyshell v1.9.0 - The Descriptors Implementation Update 🎄

> This update was released on 21st December 2026.

Welcome to **Flyshell v1.9.0**! This release has implemented the long-awaited file descriptors, paving the road for pipes and redirection in v1.10.0 as Flyshell heads into its first Christmas, and this will be the last release of the year.

#### 🌟 What's New?

Not much has been added but a lot has changed:
* File descriptors have been implemented to **all commands** across the codebase
* File descriptors have been extended to all output and input paths across the codebase - with zero print() or input() calls used*
* Unit testing for the diskops parity across legacy commands has been removed as the legacy implementations are now deprecated and **will be removed in v1.10.0**
* File descriptors have been exposed to BasePlugin. Plugin devs should ensure they use these instead of raw print() and input() calls

**Disclaimer: From v1.10.0, all installations of Flyshell will need C extensions compiled. For `pip` users, this is automatic. For `git` users, you must ensure the Flyshell C extension is compiled. This is because the Python implementations are deprecated and will be removed in v1.10.0.**

A very merry Christmas from the Flyshell development team (aka me, myself and I!) and wishing you a restful festive period 🎄.

### Flyshell v1.8.0 - The File Descriptors Update 📁

> This update was released on 6th December 2026.

Welcome to **Flyshell v1.8.0**! This release has brought a range of new and exciting features to the table, and a large overhaul of Flyshell's testing system.

#### 🌟 What's New?

Many changes have occurred:
* File descriptors have been added, but not yet implemented:
    * File descriptor 0 (`stdin`)
    * File descriptor 1 (`stdout`)
    * File descriptor 2 (`stderr`)
    * File descriptor 3 (`confirm` - non-standard used to avoid confirmations clashing with `stdin`)
* All descriptors inherit from `BaseDescriptor`, a new abstract class defined in `abstract/`
* Hardcoded constants have been largely removed and replaced with `FlyCtx`, a dynamic context object
* The test suite has been expanded to more than 600+ unit tests across all domains, split into subfolders
* Python 3.10 has been dropped

**In line with the deprecation warning issued on the release of v1.7.0, I am sorry to announce that Python 3.10 is no longer compatible with Flyshell.** Please upgrade your installation of Python to continue using Flyshell.

### Flyshell v1.7.0 - The Structural Optimisation Update 🏗️ 

> This update was released on 1st December 2026.

Welcome to **Flyshell v1.7.0**! This release has introduced new optimisation features, cleaned up Flyshell's codebase and paved the way for a large-scale expansion push.

#### 🌟 What's New?

Major refactoring has occurred:
* All modules have been converted to next-generation modules which are more efficient and easier to expand / debug
* Utility commands have been split between utilities and lifecycle management
* Large files, such as `directory.py`, have been subdivided into multiple, contained files
* Unit testing has been added to virtually all modules, pushing Flyshell's Pytest coverage to **>90%**
* Hardcoded components have been almost entirely eliminated from the codebase
* Several bug fixes have occurred

In addition, several modules have had near-total overhauls:
* **Cached Queries**: Flyshell now only contacts the database on `db dump`, `kill` (and other shutdown methods) or `reboot`, reducing I/O thrashing.
* **Smarter Package Checks**: The legacy `REQUIRED_COMPONENTS` check has been dropped entirely in favour of dynamic discovery and inspection, including database health checks and development-mode checks.

**DEPRECATION WARNING ⚠️: Flyshell compatibility with Python 3.10 is now deprecated. From v1.8.0, compatibility will be removed.**

### Flyshell v1.6.0 - The Architectural Hardening Update 💪

> This update was released on 25th November 2026.

Welcome to **Flyshell v1.6.0**! This release has introduced more than 30 targeted fixes and refactors, clearing up legacy debt and pushing Flyshell further forward.

#### 🌟 What's New?

Many bug fixes have occurred:
* The CI workflow matrixes have been streamlined to 2 targeted workflows
* Environment key parsing has been fixed to match casing and ensure multi-word plugins are accounted for
* Data deletion helpers have been added to `BasePlugin`
* Non-ASCII character issues have been fixed in `echo`
* Apostrophes are no longer stripped from valid file names within `open`

In addition, other changes have occurred:
* **Styling Improvements**: The overall look of the Flyshell CLI has been improved drastically.
* **Code Consistency**: All functions in Flyshell now strictly define return types, making development easier.
* **Seasonal Checks**: Flyshell now detects the time of year and uses this to display exciting seasonal prompts! (Of course, I think naturally this is the best feature I've added yet 😉)

### Flyshell v1.5.0 - The C Extensions Expansion Update ⚙️

> This update was released on 18th November 2026.

Welcome to **Flyshell v1.5.0**! This release has completed Flyshell's first native compiled C-binary, converting the remaining 6 `diskops.py` operations to C.

#### 🌟 What's New?

Flyshell has been heavily refactored with a huge increase in the proportion of C code:
* The remaining 6 `diskops.py` commands have been migrated to C
* `cp`, `mkdir`, `mv`, `rename`, `rm` and `rmdir` have been fully implemented in the native extension
* Python fallbacks have been added for native commands
* Existing C commands have been refactored to make them more robust
* UTF-16 wide APIs are now enforced properly on Win32 C compilations

⚠️**Warning to macOS Users**: Due to increasingly strained GitHub CI resources, macOS wheels have been disabled on versions beginning **v1.4.10** until further notice. macOS users can still install via `pip` but will require Xcode CLI Tools.

### Flyshell v1.4.0 - The Native C Extensions Update ⚡

> This update was released on 13th November 2026.

Welcome to **Flyshell v1.4.0**! This release has officially made Flyshell a polyglot ecosystem, introducing C binaries for three former `diskops.py` commands and paving the way for a major transition.

#### 🌟 What's New?

Flyshell has added compiled C binaries, introducing several refactors as a result:
* A native C extension `_native_diskops` has been added to Flyshell
* `cat`, `dir` and `touch` have been migrated to C implementations
* Python fallbacks have remained for C-extension modules
* C binaries are compiled and stored in `src/flyshell/bin` without any compiler required on your computer*

In addition, CI workflows have been expanded:
* **Trusted OIDC Publishing**: Flyshell is now published to PyPI via the official GitHub Actions OIDC workflow.
* **Automated Build Checks**: Redundant `pytest` checks have been removed in favour of compound checks.

*If installed via `pip` only. Users installing via `git` will require a compiler.

### Flyshell v1.3.0 - The Plugin Suite Update 🔗

> This update was released on 9th November 2026.

Welcome to **Flyshell v1.3.0**! This release has added many new features to Flyshell's plugin suite, enabling developers to add more complex features with more control over their plugins.

#### 🌟 What's New?

The `BasePlugin` architecture has been transformed:
* Added identifiers (`identifier`) allowing a plugin's folder name and command name to be unique
* Added API keys, defined and stored in `flyshell_keys.env`
* Added commands via `pkg` to view and modify these keys
* Added the ability to define all required API keys in list `api_keys` within the `BasePlugin` standard
* Added the ability to also define third party dependencies for plugins
* Added automatic checks for both of the above

This leaves Flyshell's plugin architecture with a wide range of new and exciting features for development.

### Flyshell v1.2.0 - The Great Refactoring Update 🔨

> This update was released on 23rd October 2026.

Welcome to **Flyshell v1.2.0**! This release has fundamentally altered how several Flyshell internals work, removing redundant and poor-quality code in favour of modern and sleek solutions ready for future building.

#### 🌟 What's New?

Many quick refactoring changes have occurred:
* Removed all lazy circular imports (like `constants.py` <> `core/directory.py`)
* Hardened restrictions on system shell execution (`sys`)
* Strengthened plugin collisions check in `core/loader.py`
* Refactored `BaseCmd` to mandate all commands return strict tuples
* Added multiple unit tests across the `builtin/` family of files

Furthermore, many system bugs have been fixed and the system has been left more extensible than ever, ready for future updates.

### Flyshell v1.1.0 - Filesystem Suite Update 💾

> This update was released on 18th October 2026.

Welcome to Flyshell v1.1.0! This release introduces a suite of native filesystem commands, eliminating the reliance on sys for basic Bash commands and reinforcing application security boundaries.

#### 🌟 What's New?

The Flyshell command suite has been expanded substantially:
* Directory management commands (`mkdir` / `rmdir`)
* File management commands (`touch` / `rm`)
* Text file inspection (`cat`)
* File copying and movement (`cp` / `mv`)
* File renaming (`rename`)
* Text relay to terminal output (`echo`)

System safety guards have been expanded:
* **Self-Deletion Protection**: Flyshell blocks all commands that target its own core package, user plugins or the application database.
* **Operating System Root Protection**: Flyshell prevents the deletion or relocation of critical system root drives (i.e. `/` and `C:\`) and essential OS user/program directories.
* **Active Working Directory Safeguards**: Flyshell will not remove the active working directory.

In addition, several general bug fixes have occurred.

### Flyshell v1.0.0 - Initial Stable Release 🚀

> This update was Flyshell's first stable release, released on 12th October 2026.

I'm excited to announce the first official stable release of **Flyshell**! Flyshell is a modular, zero-dependency command-line environment and extensible runtime interface built entirely using Python's standard library.

#### 🌟 Key Highlights

* **Zero External Dependencies**: Built entirely with native Python modules—no third-party dependencies required.
* **Extensible Plugin Engine**: Dynamic discovery and loading of custom single-file and directory plugins.
* **Session & History Persistence**: Encapsulated SQLite storage for session state, preferences, and ISO 8601 audit logging.
* **PBKDF2 HMAC Security**: Salted SHA-256 password hashing (600,000 iterations) with constant-time comparison to prevent timing attacks.
* **Command Chaining**: Built-in support for POSIX-style command operators (`;`, `&&`, `||`).
* **Cross-Platform Support**: Full native support for Windows, macOS, and Linux.

It seems like you've reached the end of the changelog...