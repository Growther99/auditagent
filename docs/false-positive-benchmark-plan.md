# False-positive benchmark plan

Published before running it, so the method cannot be tuned to the result.
Status: **plan only — no benchmark results exist yet.** Anything claiming
precision/recall numbers for AuditAgent today would be invented.

## Question
On real, public Solidity codebases, how often does AuditAgent's built-in
rule set (AA001–AA008) flag code that a human reviewer judges not to be a
real issue, and how much triage time does that cost?

## Corpus
- 10 public open-source Solidity repos, chosen before scanning by these
  criteria: MIT/Apache/BSD licensed, actively maintained or widely forked,
  1k–50k lines of Solidity, not written by this project.
- The repo list, commit SHAs, and selection date are published in the
  results file before findings are adjudicated.

## Method
1. Run `python3 auditagent.py scan <repo> --json out.json` with no
   Slither/Semgrep on PATH (built-in rules only), pinned AuditAgent version.
2. Every finding is adjudicated by hand into: true positive (real issue,
   would file it), false positive (pattern matched, code is safe), or
   informational (true but not actionable). Adjudication notes are kept
   per finding.
3. Report per rule and overall: findings, TP/FP/info counts, precision
   (TP / (TP+FP)), findings per 1k lines, and median adjudication minutes
   per finding.
4. Misses are out of scope for this benchmark (no ground-truth bug list);
   recall is not claimed.

## Rules of honesty
- No repo is dropped after scanning because its numbers look bad.
- Rule changes made in response are released as a new version and the
  benchmark is re-run, not edited in place.
- Results publish regardless of outcome, including if precision is poor.

## Timeline
Corpus selection + first run are part of the traction sprint (weeks 2–4,
Dec 2026 – Jan 2027). Results land in `docs/benchmark-results.md`.
