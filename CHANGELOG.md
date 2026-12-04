# Changelog

## 1.1 — 2026-12-04

- Preserved the original protocol, results, and analysis as `*-v1.0.json` snapshots.
- Versioned the active protocol as 1.1 and recorded an explicit two-phase analysis plan.
- Added `src/parse_raw_json.py`, an independent parser that reads immutable `response_text` values and writes derived records.
- Split the record into `evidence/initial_assessment.json` and `evidence/subsequent_analysis.json`.
- Added `evidence/parsed_responses.json` with parser provenance and a source checksum.
- Kept `response_text` unchanged; normalization is a derived view only.

## 1.0

- Initial publication of the protocol, raw observations, scoring script, and reproducibility notes.
