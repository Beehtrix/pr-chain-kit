"""An idle loop must restart on a newly activated release before launching another job."""
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
try:
    from pr_chain_kit import updates
except ImportError:
    updates = None


def main():
    target_fn = getattr(updates, "loop_restart_target", None)
    assert callable(target_fn), "loop has no pre-launch adoption decision for an activated release"
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp).resolve()
        old = root / "releases" / "v1"
        new = root / "releases" / "v2"
        old.mkdir(parents=True)
        new.mkdir()
        (root / "current").symlink_to(pathlib.Path("releases/v2"))
        assert target_fn(root, old, idle=True) == new
        assert target_fn(root, old, idle=False) is None
        assert target_fn(root, new, idle=True) is None
    print("updates loop adoption: idle loop selects activated release; busy loop remains pinned: ok")


if __name__ == "__main__":
    main()
