"""Only a TOML boolean true value opts into automatic updates."""
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "chain"))
sys.path.insert(0, str(ROOT))
import config
from pr_chain_kit import updates


def main():
    original = config.CFG_PATH
    original_env = __import__("os").environ.get("PR_CHAIN_CONFIG")
    try:
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "pr-chain.toml"
            path.write_text('[updates]\nenabled = "false"\n', encoding="utf-8")
            config.CFG_PATH = path
            assert config.updates_enabled() is False
            cfg = config.Cfg()
            cfg.load({"updates": {"enabled": "false"}}, env={}, near=path.parent, fallback=ROOT)
            assert cfg.updates_enabled is False
            path.write_text('updates = "false"\n', encoding="utf-8")
            config.CFG_PATH = path
            __import__("os").environ["PR_CHAIN_CONFIG"] = str(path)
            cfg.load({"updates": "false"}, env={}, near=path.parent, fallback=ROOT)
            assert cfg.updates_enabled is False
            assert config.updates_enabled() is False
            try:
                updates.set_enabled(True)
            except ValueError:
                pass
            else:
                raise AssertionError("setting updates in a malformed table must fail with an actionable refusal")
            assert path.read_text(encoding="utf-8") == 'updates = "false"\n'
        print("updates config: only boolean true enables automatic updates: ok")
    finally:
        config.CFG_PATH = original
        if original_env is None:
            __import__("os").environ.pop("PR_CHAIN_CONFIG", None)
        else:
            __import__("os").environ["PR_CHAIN_CONFIG"] = original_env


if __name__ == "__main__":
    main()
