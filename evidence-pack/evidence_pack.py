#!/usr/bin/env python3
"""Turn scanner/test output into a reproducible evidence bundle.

Not a scanner: it normalizes findings other tools already produced into a
maintainer-ready pack (summary, repro, invariant, patch checklist, retest).
"""
import argparse, hashlib, json, re, sys
from pathlib import Path

SEV = {"critical": 0, "high": 1, "medium": 2, "low": 3, "info": 4, "informational": 4}
LINE = re.compile(r"\[(critical|high|medium|low|info)\]\s*(.+?)(?:\s+at\s+(\S+))?$", re.I)

def fingerprint(title, location):
    return hashlib.sha256(f"{title.strip().lower()}|{location or ''}".encode()).hexdigest()[:12]

def normalize(raw):
    title = str(raw.get("title") or raw.get("name") or raw.get("check") or "Untitled finding").strip()
    sev = str(raw.get("severity") or raw.get("impact") or "info").strip().lower()
    if sev not in SEV: sev = "info"
    loc = raw.get("location") or raw.get("file") or raw.get("path") or ""
    if raw.get("line"): loc = f"{loc}:{raw['line']}"
    return {
        "id": fingerprint(title, loc), "title": title, "severity": sev,
        "location": loc or "not provided",
        "description": str(raw.get("description") or raw.get("message") or "").strip(),
        "tool": str(raw.get("tool") or raw.get("detector") or "unknown"),
        "repro_steps": raw.get("repro_steps") or [
            "Check out the exact commit recorded below.",
            "Run the recorded command against the recorded input/fixture.",
            "Observe the finding at the recorded location."],
        "invariant": raw.get("invariant") or "TODO: state the property that must always hold.",
        "patch_checklist": raw.get("patch_checklist") or [
            "Fix the root cause, not only the reported call site.",
            "Search sibling call sites for the same pattern.",
            "Add a regression test that fails before and passes after the fix."],
        "retest": raw.get("retest") or "Re-run the recorded command; finding must be absent and regression test green.",
    }

def load(path):
    text = Path(path).read_text()
    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        out = []
        for line in text.splitlines():
            m = LINE.search(line.strip())
            if m: out.append({"severity": m.group(1), "title": m.group(2), "location": m.group(3) or ""})
        return [normalize(x) for x in out]
    items = data if isinstance(data, list) else data.get("findings") or data.get("results") or [data]
    return [normalize(x) for x in items if isinstance(x, dict)]

def render(findings, meta):
    counts = {s: sum(1 for f in findings if f["severity"] == s) for s in SEV if s != "informational"}
    lines = ["# Evidence Pack", "",
             f"- Source: `{meta['source']}`", f"- Commit: `{meta['commit']}`",
             f"- Command: `{meta['command']}`",
             "- Findings: " + ", ".join(f"{k}={v}" for k, v in counts.items()), ""]
    for f in sorted(findings, key=lambda x: SEV[x["severity"]]):
        lines += [f"## [{f['severity'].upper()}] {f['title']}", "",
                  f"- ID: `{f['id']}`  Location: `{f['location']}`  Tool: {f['tool']}", "",
                  f["description"] or "_No description supplied by source tool._", "",
                  "### Reproduction", *[f"{i}. {s}" for i, s in enumerate(f["repro_steps"], 1)], "",
                  "### Invariant", f["invariant"], "",
                  "### Patch checklist", *[f"- [ ] {s}" for s in f["patch_checklist"]], "",
                  "### Retest", f["retest"], ""]
    return "\n".join(lines)

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input"); p.add_argument("--outdir", default="evidence-out")
    p.add_argument("--commit", default="not recorded"); p.add_argument("--command", default="not recorded")
    a = p.parse_args(argv)
    findings = load(a.input)
    if not findings:
        print("No findings parsed.", file=sys.stderr); return 2
    out = Path(a.outdir); out.mkdir(parents=True, exist_ok=True)
    meta = {"source": a.input, "commit": a.commit, "command": a.command}
    (out / "evidence.json").write_text(json.dumps({"meta": meta, "findings": findings}, indent=2) + "\n")
    (out / "EVIDENCE.md").write_text(render(findings, meta))
    print(f"Wrote {len(findings)} finding(s) to {out}/EVIDENCE.md and {out}/evidence.json")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
