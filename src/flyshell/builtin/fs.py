# src/flyshell/builtin/fs.py

from flyshell import constants as c
from flyshell import BaseCmd, ParentCmd, data, get_ctx, misc

import os
import sys


class FsInfo(BaseCmd):
    name = "info"
    description = "Display Flyshell system information"
    min_args = 0
    options = None
    aliases = []

    def execute(self, args: list[str]) -> tuple[int, str]:
        ctx = get_ctx()
        return (
            0,
            (
                "\nFlyshell System Information:\n"
                "System Name: Flyshell\n"
                f"System Version: {c.VERSION}\n"
                f"System Build: {c.BUILD}\n"
                f"Host Operating System: '{ctx.host_os}'\n"
                f"Installed Plugin Count: {len(ctx.plugins)}\n"
                "Original Release Date: 8th August 2026\n"
            ),
        )


class FsLicence(BaseCmd):
    name = "licence"
    description = "Display Flyshell licence conditions"
    min_args = 0
    options = None
    aliases = ["license"]

    def execute(self, args: list[str]) -> tuple[int, str]:
        return (
            0,
            (
                "\nFlyshell Licensing Information:\n"
                "Flyshell is licensed under the MIT Licence\n\n"
                "Copyright (c) 2026 kianodev\n\n"
                "Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files [the 'Software'], to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:\n\n"
                "The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.\n\n"
                "THE SOFTWARE IS PROVIDED 'AS IS', WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.\n"
            ),
        )


class FsSeason(BaseCmd):
    name = "season"
    description = "Check if Flyshell is in a seasonal mode"
    min_args = 0
    options = None
    aliases = []

    def execute(self, args: list[str]) -> tuple[int, str]:
        season = misc.get_season(return_icons=False)
        if not season:
            return (0, "\nNo seasonal modes are active at present.\n")
        icon = misc.get_season(return_icons=True)
        return (0, f"\nCurrent seasonal mode: {season} {icon}\n")


class FsStatus(BaseCmd):
    name = "status"
    description = "Return Flyshell status and runtime details"
    min_args = 0
    options = None
    aliases = []

    def execute(self, args: list[str]) -> tuple[int, str]:
        ctx = get_ctx()
        uptime = ctx.uptime()
        mins, secs = divmod(uptime, 60)
        hours, mins = divmod(mins, 60)
        uptime_str = f"{hours}h {mins}m {secs}s"
        auth_data = data.get_auth() or {}
        current_user = auth_data.get("username", "Unknown")
        cmd_history = data.get_history()
        total_history_count = len(cmd_history) if isinstance(cmd_history, list) else 0
        storage_size_str = data.get_storage_size()
        return (
            0,
            (
                "\nFlyshell System Status:\n"
                f"User: '{current_user}'\n"
                f"Session Uptime: {uptime_str}\n"
                f"Commands (Session): {ctx.session_cmd_count}\n"
                f"Commands (Lifetime): {total_history_count}\n"
                f"Working Directory: '{os.getcwd()}'\n"
                f"Storage File Size: {storage_size_str}\n"
                f"Python Environment: v{sys.version.split()[0]}\n"
                f"\nFlyshell Version {c.VERSION} (Build {c.BUILD})\n"
            ),
        )


class FsVersion(BaseCmd):
    name = "version"
    description = "Return Flyshell version and build"
    min_args = 0
    options = None
    aliases = []

    def execute(self, args: list[str]) -> tuple[int, str]:
        return (
            0,
            (
                f"\nYou are on Flyshell Version {c.VERSION}\n"
                f"Increment Identifier: {c.VERFULL}\n"
                f"Build: {c.BUILD}\n"
                f"\nFull Version Name: {c.VERFULL}-b{c.BUILD}\n"
            ),
        )


class Fs(ParentCmd):
    name = "fs"
    description = "Execute core Flyshell control and utility functions"
    aliases = []

    def get_subcommands(self) -> list[BaseCmd]:
        return [
            FsInfo(),
            FsLicence(),
            FsSeason(),
            FsStatus(),
            FsVersion(),
        ]
