"""Each PR fold owns its lock and worktree, so another PR can fold alongside it."""
import importlib.machinery
import importlib.util
import os
import pathlib
import tempfile
import types
import fcntl

ROOT = pathlib.Path(__file__).resolve().parents[2]
tmp = pathlib.Path(tempfile.mkdtemp(prefix="issue-137-fold--"))
config = ROOT / "chain/tests/test-config.toml"
os.environ["PR_CHAIN_CONFIG"] = str(config)
os.environ["KIT_WORK"] = str(tmp / "work")
(tmp / "work").mkdir()
os.environ["PR_CHAIN_WT_ROOT"] = str(tmp / "wt")
loader = importlib.machinery.SourceFileLoader("prchain_issue_137", str(ROOT / "bin/pr-chain"))
spec = importlib.util.spec_from_loader(loader.name, loader)
pc = importlib.util.module_from_spec(spec)
loader.exec_module(pc)

pc.kit = types.SimpleNamespace(TRAIN=tmp / "fold")
locks = []
fold_envs = []

def sh(*cmd, **kwargs):
    if any("fold.py" in str(arg) for arg in cmd):
        fold_envs.append(kwargs.get("env", {}).get("KIT_TRAIN"))
    return types.SimpleNamespace(returncode=0, stdout="", stderr="")

pc.sh = sh
pc.fetch = lambda info: "main"
pc.branch_head = lambda info: "head"
pc.needs_main = lambda head, main: True
pc.contains_main = lambda head, main: False
pc.ledger = lambda **kwargs: None
pc.log = lambda message: None
pc.pr_info = lambda pr: {"headRefOid": "head"}

# Replace flock only to observe the lock file; the test has no competing processes.
real_flock = fcntl.flock

def observe_flock(fd, operation):
    if operation == fcntl.LOCK_EX:
        locks.append(pathlib.Path(fd.name))
    return real_flock(fd, operation)

fcntl.flock = observe_flock
try:
    pc.fold(137, {"isCrossRepository": False, "headRefOid": "head"})
    pc.fold(138, {"isCrossRepository": False, "headRefOid": "head"})
finally:
    fcntl.flock = real_flock

assert len(set(fold_envs)) == 2, f"different PRs used the same fold worktree: {fold_envs}"
assert len(set(locks)) == 2, f"different PRs used the same fold lock: {locks}"
print("PASS: concurrent PR folds use distinct locks and worktrees")
