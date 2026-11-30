"""The real bubblewrap probe is Linux-only even when command discovery is mocked."""
import pathlib
import runpy
import subprocess
import sys

test_path = pathlib.Path(__file__).with_name("test_sandbox_profiles.py")
real_platform = sys.platform
real_run = subprocess.run


def reject_bwrap_on_macos(command, *args, **kwargs):
    if command and command[0] == "/usr/bin/bwrap":
        raise AssertionError("macOS must skip the Linux-only bubblewrap probe")
    return real_run(command, *args, **kwargs)


sys.platform = "darwin"
subprocess.run = reject_bwrap_on_macos
try:
    runpy.run_path(str(test_path), run_name="__main__")
finally:
    subprocess.run = real_run
    sys.platform = real_platform

print("macOS sandbox profile probe skipped")
