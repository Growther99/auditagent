# Changelog

All notable changes to AuditAgent OSS are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/);
versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added
- Evidence workflow modules (offline, zero dependencies, fixtures only):
  `evidence-pack/` (scanner/test output -> reproducible Markdown+JSON bundle
  with repro, invariant, patch checklist and retest), `tx-risk/` (tx
  simulation JSON -> plain English/Indonesian risk summary), and
  `invariant-scaffold/` (Anchor/Solidity invariant templates for signer,
  PDA/ownership, CPI, upgrade authority and oracle staleness). 8 module
  tests. Positioning: evidence, not another scanner.

## [0.1.0] - 2026-12-27

First tagged release. Honest scope: a demo / pre-Milestone-1 CLI, not a
replacement for a professional audit.

### Added
- Offline Solidity scanner (`auditagent.py`, zero dependencies, Python 3):
  8 built-in rules (AA001 tx.origin auth, AA002 reentrancy pattern,
  AA003 unchecked low-level call, AA004 delegatecall to variable target,
  AA005 block.timestamp in critical logic, AA006 floating pragma,
  AA007 selfdestruct, AA008 unguarded fund-moving function).
- Heuristic triage fallback: dedupe, confidence scoring, severity ordering,
  Markdown + JSON reports in the shape the planned LLM triage layer will fill.
- Slither/Semgrep auto-detection when present on `PATH` (skipped cleanly
  when absent; noted in the report).
- Bundled intentionally-vulnerable demo target
  (`examples/vulnerable-vault`) with a reproducible expected result:
  7 findings after triage (3 high, 3 medium, 1 low), enforced in CI.
- Example report (Markdown + JSON) and an illustrative Nosana job spec.
- SECURITY.md (private vulnerability reporting) and GOVERNANCE.md.
- CI on Python 3.11/3.12 running the demo scan as a regression gate.
- Issue templates (bug, false positive) and a published
  [false-positive benchmark plan](docs/false-positive-benchmark-plan.md).

### Known limitations
- Pattern-based rules: expect false positives and false negatives; every
  finding needs human verification before action.
- Solidity only today. No LLM triage yet (planned Milestone 1), no
  cross-contract or bytecode analysis.
