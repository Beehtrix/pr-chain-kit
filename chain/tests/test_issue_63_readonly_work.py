"""Read-only commands reject a missing work folder without creating it."""
import os
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
tmp = pathlib.Path(tempfile.mkdtemp(prefix="pr-chain-issue-63-"))
work = tmp / "missing-work"
env = dict(os.environ)
env.update(
    HOME=str(tmp / "home"),
    KIT_WORK=str(work),
    PR_CHAIN_CONFIG=str(ROOT / "chain/tests/test-config.toml"),
)

for args in (("status",), ("pick",), ("report", "--no-git")):
    result = subprocess.run(
        [sys.executable, "-B", str(ROOT / "bin/pr-chain"), *args],
        check=False,
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
    )
    expected = f"pr-chain: work folder does not exist: {work}"
    lines = (result.stdout + result.stderr).splitlines()
    if result.returncode != 1 or lines != [expected] or work.exists():
        print(
            f"FAIL {args[0]}: rc={result.returncode}, lines={lines!r}, "
            f"work_exists={work.exists()}"
        )
        sys.exit(1)
    print(f"ok   {args[0]} rejects missing work without creating it")

if (work / "scratch-home").exists():
    print("FAIL scratch-home was created")
    sys.exit(1)
print("ok   scratch-home remains absent")
print("PASS")
