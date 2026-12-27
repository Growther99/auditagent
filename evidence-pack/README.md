# evidence-pack

Scanner/test output -> reproducible evidence bundle (`EVIDENCE.md` + `evidence.json`): severity summary, fingerprint IDs, repro steps, invariant, patch checklist, retest, recorded commit + command. Consumes output from existing tools (Slither/Aderyn/Semgrep/AuditAgent); it is not another scanner.

```bash
git clone https://github.com/Growther99/auditagent && cd auditagent
python3 evidence-pack/evidence_pack.py evidence-pack/fixtures/scanner.json --outdir /tmp/evidence --commit <sha> --command "<cmd>"
```
