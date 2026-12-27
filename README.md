# AuditAgent OSS

[![CI](https://github.com/Growther99/auditagent/actions/workflows/ci.yml/badge.svg)](https://github.com/Growther99/auditagent/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Who this is for:** maintainers of small open-source Solidity projects who
cannot afford a five-figure audit and want a free, offline first pass that
turns raw scanner noise into a short, severity-ordered report.

**One-command demo** (zero dependencies, Python 3):

```bash
git clone https://github.com/Growther99/auditagent && cd auditagent
python3 auditagent.py scan examples/vulnerable-vault --out report.md
# scanned 1 .sol file(s), 7 finding(s) after triage (3 high, 3 medium, 1 low)
```

**Limitations, honestly:** demo / pre-Milestone-1. Rules are pattern-based,
so expect false positives and false negatives; there is no LLM triage yet
and no substitute for a professional audit. The
[false-positive benchmark plan](docs/false-positive-benchmark-plan.md) is
published before any results exist.

**Responsible use:** scan code you own or are authorized to assess; verify
every finding by hand before acting on it or disclosing it. Security policy:
[SECURITY.md](SECURITY.md) · Governance: [GOVERNANCE.md](GOVERNANCE.md) ·
Changes: [CHANGELOG.md](CHANGELOG.md)

---

Open-source security audit assistant that runs LLM triage on
[Nosana](https://nosana.com) GPUs — static analysis finds candidate issues,
an open-weight model on decentralized compute filters false positives and
writes maintainer-ready reports.

Small open-source projects can't afford five-figure audits, and raw scanner
output is mostly noise. AuditAgent OSS combines deterministic static
analysis (built-in Solidity rules today; Slither/Semgrep when available)
with an agentic LLM triage layer: ingest a public repo → scan → send
candidate findings plus code context to an open-weight model (Qwen/Llama
class) deployed on Nosana → structured report with severity, plain-language
explanation, and reproduction steps.

## Status

Demo / pre-Milestone-1. The CLI in this repo runs fully offline today:
built-in rules + a local heuristic triage fallback that produces the exact
report shape the LLM layer will fill. The Nosana deployment (batch LLM
inference jobs per audit) is Milestone 1 of the Nosana Grants proposal.

## Quick start

```bash
python3 auditagent.py scan path/to/contracts \
    --out report.md --json report.json \
    --emit-nosana-job nosana-job.json
```

Try the bundled demo target (intentionally vulnerable, written for this
demo — do not deploy):

```bash
python3 auditagent.py scan examples/vulnerable-vault \
    --out examples/report-example.md
# scanned 1 .sol file(s), 7 finding(s) after triage (3 high, 3 medium, 1 low)
```

See [`examples/report-example.md`](examples/report-example.md) for the
generated report and [`examples/nosana-job.example.json`](examples/nosana-job.example.json)
for the illustrative Nosana job spec the triage workload will run as.

## How it works

1. **Ingest** — walk a repo for Solidity sources.
2. **Static scan** — built-in rules (reentrancy pattern, `tx.origin` auth,
   unchecked calls, `delegatecall`, timestamp logic, floating pragma,
   `selfdestruct`, unguarded fund-moving functions); Slither/Semgrep are
   picked up automatically when present on `PATH`.
3. **Triage** — dedupe, confidence scoring, severity ordering. Locally this
   is a heuristic fallback; in production the same finding+context payload
   goes to an open-weight LLM on Nosana GPUs, which verifies each finding,
   filters false positives, and writes the explanation/reproduction steps.
4. **Report** — Markdown for humans, JSON for tooling/CI.

## Roadmap (Nosana Grants, 10 weeks)

- **M1 (wk 1–4)** Core pipeline on Nosana: CLI + Slither/Semgrep + LLM
  inference jobs on Nosana GPUs; demo audits of 3 real OSS repos.
- **M2 (wk 5–8)** Triage agent loop (verify → dedupe → score → explain);
  public false-positive benchmark across 10 repos.
- **M3 (wk 9–10)** Maintainer-ready v1.0: docs, GitHub Action template,
  Nosana deployment guide, 5 free pilot audits for small OSS projects,
  published cost-per-audit numbers.

## License

MIT — see [LICENSE](LICENSE).
