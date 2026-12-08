# src/flyshell/main.py

import os
import sys


def _fallback_criterr(msg: str) -> None:
    prefix = "\n❌ CRITICAL ERROR: " if sys.stderr.isatty() else ""
    sys.stderr.write(f"{prefix}{msg}\n")
    sys.stderr.flush()


def main() -> None:
    os.system("")
    print("\033[H\033[2J", end="")
    print("\nLaunch process initiated. Flyshell is checking it is able to launch...")
    stdout = None
    stderr = None
    stdin = None
    try:
        from flyshell.descriptors import stderr as _stderr
        from flyshell.descriptors import stdin as _stdin
        from flyshell.descriptors import stdout as _stdout

        stdout = _stdout
        stderr = _stderr
        stdin = _stdin
    except Exception as e:
        _fallback_criterr("Flyshell lacks the required modules to start.")
        sys.stderr.write(f"Details: {e}\n")
        sys.stderr.flush()
        sys.exit(1)

    try:
        from flyshell import startup

        if startup.run_preflight():
            startup.launch()
        else:
            sys.exit(1)
    except SystemExit:
        raise
    except KeyboardInterrupt:
        stdout("\n\nFlyshell session terminated, shutting down...\n")
        sys.exit(0)
    except Exception as e:
        stderr.criterr("An unexpected error occurred.")
        stderr(f"Error details: {e}")
        stderr("We don't really know what happened there. Sorry about that.\n")
        stdout("Print traceback message? Default is N.")
        choice = stdin("[y/n]?: ")
        if choice.lower() == "y":
            import traceback

            raw = traceback.extract_tb(e.__traceback__)
            last_frame = raw[-1]
            stderr("\nTraceback details:")
            stderr(f"File: '{last_frame[0]}'")
            stderr(f"Line: {last_frame[1]}")
            stderr(f"Exception message: '{e}'")
        sys.exit(1)
    finally:
        try:
            from flyshell import startup

            startup.shutdown()
        except ImportError:
            pass


if __name__ == "__main__":
    main()
