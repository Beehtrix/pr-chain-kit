#!/usr/bin/env python3
"""Only a TOML boolean true value opts into automatic updates."""
import pathlib
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "chain"))
import config


def main():
    original = config.CFG_PATH
    try:
        with tempfile.TemporaryDirectory() as tmp:
            path = pathlib.Path(tmp) / "pr-chain.toml"
            path.write_text('[updates]\nenabled = "false"\n', encoding="utf-8")
            config.CFG_PATH = path
            assert config.updates_enabled() is False
            cfg = config.Cfg()
            cfg.load({"updates": {"enabled": "false"}}, env={}, near=path.parent, fallback=ROOT)
            assert cfg.updates_enabled is False
        print("updates config: only boolean true enables automatic updates: ok")
    finally:
        config.CFG_PATH = original


if __name__ == "__main__":
    main()
