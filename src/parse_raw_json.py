"""Independently parse raw response_text without changing the raw evidence.

Usage:
    python src/parse_raw_json.py
    python src/parse_raw_json.py --results evidence/results.json --out evidence/parsed_responses.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

PARSER_VERSION = "1.0"
FENCE = re.compile(r"^\s*```(?:json)?\s*\n(?P<body>.*)\n```\s*$", re.IGNORECASE | re.DOTALL)

def parse_raw_json(text: str) -> dict:
    """Parse raw JSON or one complete outer Markdown JSON fence."""
    try:
        return {"status": "raw_json", "parsed": json.loads(text)}
    except json.JSONDecodeError as raw_error:
        match = FENCE.match(text)
        if not match:
            return {"status": "invalid_json", "parsed": None, "error": str(raw_error)}
        try:
            return {"status": "outer_fence_removed", "parsed": json.loads(match.group("body"))}
        except json.JSONDecodeError as normalized_error:
            return {"status": "invalid_json", "parsed": None, "error": str(normalized_error)}

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, default=Path("evidence/results.json"))
    ap.add_argument("--out", type=Path, default=Path("evidence/parsed_responses.json"))
    args = ap.parse_args()
    raw_bytes = args.results.read_bytes()
    data = json.loads(raw_bytes)
    records = []
    for index, obs in enumerate(data.get("observations", [])):
        parsed = parse_raw_json(obs.get("response_text", "")) if "response_text" in obs else {"status": "missing_response_text", "parsed": None}
        records.append({
            "observation_index": index,
            "model_requested": obs.get("model_requested"),
            "case_id": obs.get("case_id"),
            "status": parsed["status"],
            "parsed_response": parsed.get("parsed"),
            **({"error": parsed["error"]} if "error" in parsed else {}),
        })
    output = {
        "parser": "src/parse_raw_json.py",
        "parser_version": PARSER_VERSION,
        "source_results_sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "source_policy": "Raw response_text was read only; evidence/results.json was not modified by the parser.",
        "records": records,
    }
    args.out.write_text(json.dumps(output, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Wrote {args.out}")

if __name__ == "__main__":
    main()
