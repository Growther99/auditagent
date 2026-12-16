# AuditAgent OSS — Pitch Deck (Nosana Grants)

7 slides. HTML version: `pitch-deck.html` (open in browser, print to PDF).

---

## Slide 1 — Title

**AuditAgent OSS**
Security audits for open-source maintainers, powered by Nosana GPUs.

Static analysis finds candidate issues. An open-weight LLM on decentralized
compute filters the noise and writes the report a maintainer can act on.

Solo builder, Indonesia · MIT open-source · Nosana Grants ask: $8,000

## Slide 2 — Problem

- Small OSS projects can't afford five-figure security audits.
- Free scanners (Slither, Semgrep) bury maintainers in false positives —
  triage is the expensive, expert part.
- Running a capable open-weight model (14–32B) over a whole repo needs GPU
  time a solo maintainer doesn't have.
- Result: vulnerabilities ship in exactly the long tail of OSS that
  everyone depends on.

## Slide 3 — Solution / demo (working today)

Pipeline: **ingest repo → static scan → LLM triage on Nosana → report**

Demo CLI already runs offline (built-in rules + heuristic triage fallback,
same report shape the LLM layer fills):

```
$ python3 auditagent.py scan examples/vulnerable-vault
scanned 1 .sol file(s), 7 finding(s) after triage (3 high, 3 medium, 1 low)
```

Sample report: reentrancy pattern, `tx.origin` authorization, unchecked
call — each with location, explanation, and reproduction steps.
(`auditagent/examples/report-example.md`)

## Slide 4 — Why Nosana (compute is the core workload)

- Every audit = batch LLM inference jobs: per-finding triage, code-context
  summarization, report generation.
- M2 agent loop (verify → dedupe → score → explain) multiplies GPU-minutes
  per audit — recurring, measurable demand.
- Grant GPU credits fund a public 10-repo benchmark + 5 free pilot audits.
- We publish cost-per-audit numbers so other DevTool builders can replicate
  the setup on Nosana.

## Slide 5 — Roadmap & milestones (10 weeks)

| Milestone | Weeks | Deliverable | Tranche |
|---|---|---|---|
| M1 Core pipeline on Nosana | 1–4 | CLI + Slither/Semgrep + LLM jobs on Nosana; 3 real OSS demo audits | $3,000 |
| M2 Triage agent + benchmark | 5–8 | Agent loop; public false-positive benchmark, 10 repos; v0.2 | $3,000 |
| M3 Maintainer-ready release | 9–10 | v1.0, docs, GitHub Action, deploy guide, 5 pilot audits | $2,000 |

Every milestone is publicly verifiable: repo, reports, benchmark data,
Nosana job logs.

## Slide 6 — Team & traction (honest)

- Solo builder based in Indonesia, building with AI-agent assistance.
- Active security researcher in 2026: vulnerability reports with
  reproducible PoCs submitted to multiple bug bounty programs (smart
  contract + web). Scanner-noise triage is the daily workflow this tool
  automates — built by its own first user.
- No claimed users or revenue. Open-source-first: tool, benchmark, and
  deployment guides all public.

## Slide 7 — The ask

**$8,000 total** — bottom of the $5k–50k range, sized for a solo builder:

- $5,000 USDC — development time, milestone-based
- $1,500 NOS
- $1,500 Nosana GPU credits — spent directly on audit inference + benchmark

Nosana gets a flagship developer-tooling workload with recurring GPU
demand, public cost benchmarks, and 5 pilot OSS projects onboarded as
visible users.
