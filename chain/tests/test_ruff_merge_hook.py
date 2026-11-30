"""A merge's imported main-branch Ruff debt does not block its merge commit."""
import atexit
import importlib.util
import pathlib
import shutil
import subprocess
import tempfile

root = pathlib.Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location("ruff_gate", root / "chain/ruff_gate.py")
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
tmp = pathlib.Path(tempfile.mkdtemp(prefix="ruff-merge-hook-")).resolve()
atexit.register(shutil.rmtree, tmp, True)


def git(*args, check=True):
    return subprocess.run(
        ["git", "-C", str(tmp), "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],
        capture_output=True, text=True, check=check,
    )


git("init", "-q", "-b", "main")
(tmp / "README.md").write_text("base\n")
git("add", "README.md")
git("commit", "-m", "base")
base = git("rev-parse", "HEAD").stdout.strip()
git("checkout", "-b", "pr")
gate.install_hook(tmp, "/usr/bin/python3", root / "chain/ruff_gate.py")
git("checkout", "-b", "main", base)
(tmp / "main_debt.py").write_text("import os\nprint('main')\n")
git("add", "main_debt.py")
git("commit", "-m", "main lint debt")
git("checkout", "pr")
git("merge", "--no-ff", "--no-commit", "main")
merged = git("commit", "-m", "merge main", check=False)
assert merged.returncode == 0, merged.stderr
print("test_ruff_merge_hook: PASS (main branch Ruff debt does not block merge)")
