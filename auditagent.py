#!/usr/bin/env python3
"""AuditAgent OSS — demo CLI.

Pipeline: ingest repo -> static scan (built-in Solidity rules, plus Slither /
Semgrep when available on PATH) -> triage layer (heuristic locally; the same
finding+context payload is what gets sent to an open-weight LLM running on
Nosana GPUs in the full version) -> structured Markdown/JSON report.

Usage:
    python3 auditagent.py scan <path> [--out report.md] [--json report.json]
    python3 auditagent.py scan <path> --emit-nosana-job job.json
"""
import argparse
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

# ---------------------------------------------------------------- rules ----
# Each rule: id, severity, title, regex, explanation, reproduction hint.
RULES = [
    ("AA001", "high", "tx.origin used for authorization",
     r"tx\.origin",
     "tx.origin returns the original EOA, not the immediate caller. Any "
     "contract the owner interacts with can trick the owner into authorizing "
     "calls here (phishing via intermediary contract).",
     "Deploy an intermediary contract that calls the guarded function; call "
     "it from the owner account and observe authorization succeeding."),
    ("AA002", "high", "External call before state update (reentrancy pattern)",
     r"\.call\{[^}]*value\s*:",
     "ETH is sent via low-level call. If balances/state are updated after "
     "this call, a malicious receiver can re-enter and withdraw repeatedly.",
     "Deploy a receiver contract whose fallback re-calls the withdraw "
     "function; check whether it can drain more than its balance."),
    ("AA003", "medium", "Unchecked low-level call return value",
     r"^\s*\w+\.call[({]",
     "The boolean success value of .call is discarded, so a failed transfer "
     "can be silently treated as successful.",
     "Point the call at a contract that always reverts and check whether "
     "accounting still credits the transfer."),
    ("AA004", "high", "delegatecall to a variable target",
     r"\.delegatecall\(",
     "delegatecall executes foreign code in this contract's storage context. "
     "If the target is attacker-influenced, storage (including owner) can "
     "be overwritten.",
     "Check who can set the delegatecall target; try pointing it at a "
     "contract that writes slot 0."),
    ("AA005", "medium", "block.timestamp used in critical logic",
     r"block\.timestamp|now\s*[<>=]",
     "Miners/validators can skew block.timestamp by seconds. Using it for "
     "lotteries, deadlines with tight margins, or randomness is unsafe.",
     "Assess the value at stake within a ~15 second skew window."),
    ("AA006", "low", "Floating pragma",
     r"pragma solidity \^",
     "A floating pragma lets the contract compile with untested compiler "
     "versions. Pin an exact version for production deployments.",
     "Compile with the newest allowed version and diff behavior."),
    ("AA007", "medium", "selfdestruct present",
     r"selfdestruct\(|suicide\(",
     "selfdestruct can force-send ETH and (pre-Cancun semantics aside) "
     "destroy logic other contracts may depend on. Verify who can trigger it.",
     "Check access control on every path reaching selfdestruct."),
    ("AA008", "medium", "Public/external function moving funds without visible access control",
     r"function\s+(withdraw|mint|drain|sweep)\w*\s*\([^)]*\)\s+(public|external)(?![^{]*onlyOwner)",
     "A fund-moving function is externally callable and no onlyOwner-style "
     "modifier is visible on the declaration line. Confirm authorization "
     "inside the body.",
     "Call the function from a fresh account on a fork and see if funds move."),
]

SEVERITY_ORDER = {"high": 0, "medium": 1, "low": 2, "info": 3}
TEST_HINTS = ("test", "mock", "fixture", "example", "sample")


def scan_file(path: Path, root: Path):
    findings = []
    try:
        lines = path.read_text(errors="replace").splitlines()
    except OSError:
        return findings
    rel = str(path.relative_to(root)) if path.is_relative_to(root) else str(path)
    for rule_id, severity, title, pattern, why, repro in RULES:
        rx = re.compile(pattern)
        for i, line in enumerate(lines, 1):
            if line.strip().startswith(("//", "*", "/*")):
                continue  # comments are not code; LLM triage handles prose
            if rx.search(line):
                findings.append({
                    "id": rule_id, "severity": severity, "title": title,
                    "file": rel, "line": i, "code": line.strip()[:160],
                    "explanation": why, "reproduction": repro,
                    "source": "builtin-rules",
                })
    return findings


def run_external_scanners(root: Path):
    """Run Slither/Semgrep if installed; return (notes, extra_findings)."""
    notes, extra = [], []
    if shutil.which("slither"):
        try:
            proc = subprocess.run(
                ["slither", str(root), "--json", "-"],
                capture_output=True, text=True, timeout=300)
            data = json.loads(proc.stdout or "{}")
            for det in data.get("results", {}).get("detectors", []):
                extra.append({
                    "id": "SLITHER-" + det.get("check", "unknown"),
                    "severity": {"High": "high", "Medium": "medium",
                                 "Low": "low"}.get(det.get("impact"), "info"),
                    "title": det.get("check", "slither finding"),
                    "file": "", "line": 0,
                    "code": (det.get("description") or "")[:160],
                    "explanation": det.get("description", ""),
                    "reproduction": "See Slither detector documentation.",
                    "source": "slither",
                })
            notes.append(f"Slither: ran, {len(extra)} detector result(s).")
        except Exception as exc:  # keep demo resilient
            notes.append(f"Slither: present but failed ({exc}).")
    else:
        notes.append("Slither: not on PATH (skipped; built-in rules only).")
    if shutil.which("semgrep"):
        notes.append("Semgrep: present (ruleset wiring lands in M1).")
    else:
        notes.append("Semgrep: not on PATH (skipped).")
    return notes, extra


def triage(findings):
    """Local heuristic stand-in for the LLM triage layer.

    In the full version this payload (finding + code context) is sent to an
    open-weight model on Nosana GPUs, which verifies, dedupes, scores and
    explains. Here we dedupe and down-rank findings in test/example paths
    so the report shape is identical and demoable offline.
    """
    seen, kept = set(), []
    for f in findings:
        key = (f["id"], f["file"], f["line"])
        if key in seen:
            continue
        seen.add(key)
        f = dict(f)
        f["confidence"] = "likely"
        if any(h in f["file"].lower() for h in TEST_HINTS):
            f["confidence"] = "review (test/example path)"
        kept.append(f)
    kept.sort(key=lambda f: (SEVERITY_ORDER.get(f["severity"], 9),
                             f["file"], f["line"]))
    return kept


def render_markdown(target, findings, notes):
    counts = {}
    for f in findings:
        counts[f["severity"]] = counts.get(f["severity"], 0) + 1
    out = [f"# AuditAgent OSS report — `{target}`", "",
           f"Findings after triage: **{len(findings)}** "
           f"(high {counts.get('high',0)}, medium {counts.get('medium',0)}, "
           f"low {counts.get('low',0)})", "",
           "Scanner notes: " + " ".join(notes), ""]
    for f in findings:
        out += [f"## [{f['severity'].upper()}] {f['id']} — {f['title']}", "",
                f"- Location: `{f['file']}:{f['line']}`",
                f"- Code: `{f['code']}`",
                f"- Confidence (triage): {f['confidence']}",
                f"- Why it matters: {f['explanation']}",
                f"- Reproduction: {f['reproduction']}", ""]
    out += ["---",
            "_Generated by AuditAgent OSS demo CLI. Triage shown here is the "
            "local heuristic fallback; production triage runs an open-weight "
            "LLM on Nosana GPUs._"]
    return "\n".join(out) + "\n"


def nosana_job_spec(findings):
    """Example Nosana job definition for the LLM triage workload (M1)."""
    return {
        "version": "0.1",
        "type": "container",
        "meta": {"trigger": "auditagent-triage",
                 "findings": len(findings)},
        "ops": [{
            "type": "container/run",
            "id": "llm-triage",
            "args": {
                "image": "docker.io/library/python:3.12-slim",
                "gpu": True,
                "cmd": ["python3", "-m", "auditagent.triage_worker",
                        "--model", "qwen2.5-14b-instruct",
                        "--input", "/data/findings.json",
                        "--output", "/data/report.json"],
            },
        }],
        "_note": "Illustrative job spec for Milestone 1; image/model pinned "
                 "during M1 deployment on Nosana.",
    }


def main(argv=None):
    ap = argparse.ArgumentParser(prog="auditagent")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sc = sub.add_parser("scan", help="scan a repo/path of Solidity sources")
    sc.add_argument("path")
    sc.add_argument("--out", help="write Markdown report here")
    sc.add_argument("--json", help="write JSON findings here")
    sc.add_argument("--emit-nosana-job", help="write example Nosana job spec")
    args = ap.parse_args(argv)

    root = Path(args.path).resolve()
    if not root.exists():
        print(f"error: {root} does not exist", file=sys.stderr)
        return 2
    sol_files = [root] if root.suffix == ".sol" else sorted(root.rglob("*.sol"))
    findings = []
    for f in sol_files:
        findings += scan_file(f, root if root.is_dir() else root.parent)
    notes, extra = run_external_scanners(root)
    findings = triage(findings + extra)

    report = render_markdown(args.path, findings, notes)
    if args.out:
        Path(args.out).write_text(report)
        print(f"wrote {args.out}")
    else:
        print(report)
    if args.json:
        Path(args.json).write_text(json.dumps(
            {"target": args.path, "notes": notes, "findings": findings},
            indent=2) + "\n")
        print(f"wrote {args.json}")
    if args.emit_nosana_job:
        Path(args.emit_nosana_job).write_text(
            json.dumps(nosana_job_spec(findings), indent=2) + "\n")
        print(f"wrote {args.emit_nosana_job}")
    print(f"scanned {len(sol_files)} .sol file(s), "
          f"{len(findings)} finding(s) after triage")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
