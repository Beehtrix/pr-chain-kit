"""Malformed ledger data should not crash issue spend simulation."""
import json

from chain.spend_simulate import estimate


def test_non_object_ledger_rows_are_skipped(tmp_path):
    ledger = tmp_path / "ledger.jsonl"
    ledger.write_text(
        json.dumps(["not", "a", "row"]) + "\n"
        + json.dumps({"stage": "agent", "role": "build", "tokens": 100}) + "\n"
    )
    result = estimate([12], ledger, {}, review_rounds=1)
    assert result["samples"]["build"] == [{"stage": "agent", "role": "build", "tokens": 100}]


def test_non_finite_metric_is_not_usable(tmp_path):
    ledger = tmp_path / "ledger.jsonl"
    rows = [{"stage": "agent", "role": "build", "tokens": value} for value in (1, 2, float("inf"))]
    ledger.write_text("\n".join(json.dumps(row) for row in rows) + "\n")
    result = estimate([12], ledger, {}, review_rounds=1)
    assert result["totals"]["tokens"] is None
