#!/usr/bin/env python3
"""The kit config must start a seeded copy of its own board for UI review."""
import pathlib
import tomllib

ROOT = pathlib.Path(__file__).resolve().parents[2]
config = tomllib.loads((ROOT / "pr-chain.toml").read_text())
script = ROOT / config["ui"]["stack_script"]
assert config["ui"]["enabled"] is True
assert script.is_file(), "kit UI stack script is missing"
