"""The stage hook rejects new Ruff findings and accepts clean staged Python."""
import importlib.util
import pathlib
import subprocess
import sys
import tempfile

root = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("ruff_gate", root / "chain/ruff_gate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
tmp = pathlib.Path(tempfile.mkdtemp(prefix="ruff-precommit-")).resolve()


def git(*args, check=True):
    return subprocess.run(
        ["git", "-C", str(tmp), "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],
        capture_output=True, text=True, check=check,
    )


git("init", "-q", "-b", "main")
gate.install_hook(tmp, sys.executable, root / "chain/ruff_gate.py")
(tmp / "sample.py").write_text("import os\nprint('ok')\n")
git("add", "sample.py")
rejected = git("commit", "-m", "bad import", check=False)
assert rejected.returncode != 0 and "F401" in rejected.stderr, rejected.stderr

(tmp / "sample.py").write_text("print('ok')\n")
git("add", "sample.py")
accepted = git("commit", "-m", "clean")
assert accepted.returncode == 0, accepted.stderr
print("test_ruff_precommit: PASS (new F401 rejected; clean commit accepted)")
