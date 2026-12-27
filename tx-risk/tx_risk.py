#!/usr/bin/env python3
"""Explain a transaction simulation in plain language.

Input is a simulation fixture (JSON), never a live transaction. Highlights
asset movements, approvals/delegates, and authority changes a signer may miss.
"""
import argparse, json, sys
from pathlib import Path

UNLIMITED = {"unlimited", "max", "2^256-1", "18446744073709551615"}

def explain(tx, lang="en"):
    risks, movements = [], []
    for m in tx.get("movements", []):
        movements.append(f"{m.get('amount','?')} {m.get('asset','?')}: {m.get('from','?')} -> {m.get('to','?')}")
        if m.get("to_unknown"):
            risks.append(("high", "Assets go to an address not in the known-address list.",
                          "Aset dikirim ke alamat yang tidak ada di daftar alamat dikenal."))
    for a in tx.get("approvals", []):
        amt = str(a.get("amount", "")).lower()
        if amt in UNLIMITED:
            risks.append(("critical", f"Unlimited approval for {a.get('asset','?')} to {a.get('spender','?')}: it can move the full balance later.",
                          f"Approval tanpa batas untuk {a.get('asset','?')} ke {a.get('spender','?')}: saldo penuh bisa dipindahkan nanti."))
        else:
            risks.append(("medium", f"Approval of {a.get('amount')} {a.get('asset','?')} to {a.get('spender','?')}.",
                          f"Approval {a.get('amount')} {a.get('asset','?')} ke {a.get('spender','?')}."))
    for c in tx.get("authority_changes", []):
        risks.append(("critical", f"Authority change: {c.get('role','authority')} {c.get('from','?')} -> {c.get('to','?')}.",
                      f"Perubahan authority: {c.get('role','authority')} {c.get('from','?')} -> {c.get('to','?')}."))
    if tx.get("upgrade"):
        risks.append(("high", "This transaction upgrades program/contract code.",
                      "Transaksi ini meng-upgrade kode program/kontrak."))
    if not risks:
        risks.append(("info", "No approval, authority change, upgrade, or unknown-recipient movement detected in the simulation.",
                      "Tidak ada approval, perubahan authority, upgrade, atau kiriman ke alamat tak dikenal dalam simulasi."))
    order = {"critical": 0, "high": 1, "medium": 2, "info": 3}
    risks.sort(key=lambda r: order[r[0]])
    idx = 1 if lang == "id" else 0
    return {"chain": tx.get("chain", "unknown"),
            "verdict": risks[0][0],
            "movements": movements,
            "risks": [{"severity": s, "message": r[idx]} for s, *r in
                      [(x[0], x[1], x[2]) for x in risks]]}

def render(result, lang):
    head = "# Penjelasan Risiko Transaksi" if lang == "id" else "# Transaction Risk Summary"
    move = "## Pergerakan aset" if lang == "id" else "## Asset movements"
    risk = "## Risiko" if lang == "id" else "## Risks"
    lines = [head, "", f"- Chain: {result['chain']}", f"- Verdict: **{result['verdict'].upper()}**", "", move]
    lines += [f"- {m}" for m in result["movements"]] or ["- (none / tidak ada)"]
    lines += ["", risk] + [f"- [{r['severity'].upper()}] {r['message']}" for r in result["risks"]]
    return "\n".join(lines) + "\n"

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input"); p.add_argument("--lang", choices=["en", "id"], default="en")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    tx = json.loads(Path(a.input).read_text())
    result = explain(tx, a.lang)
    print(json.dumps(result, indent=2) if a.json else render(result, a.lang), end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
