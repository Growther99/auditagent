#!/usr/bin/env python3
"""Generate invariant test scaffolds devs otherwise write from scratch.

Covers the checks small teams skip: signer, PDA/ownership, CPI/calls,
upgrade authority, oracle staleness. Output is a starting point to adapt.
"""
import argparse, json
from pathlib import Path

CHECKS = ["signer", "pda_ownership", "cpi_target", "upgrade_authority", "oracle_staleness"]

SOLIDITY = """// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;
// Invariant scaffold for {name}. Adapt actors/targets, run: forge test
// Checks: signer/onlyOwner, ownership, external-call target allowlist,
// upgrade authority + timelock, oracle staleness/heartbeat.
contract {name}InvariantTest {{
    function invariant_authorityNeverChangesWithoutTimelock() public pure {{
        // TODO: assert owner/admin equals expected unless timelock elapsed.
        assert(true);
    }}
    function invariant_oraclePriceIsFresh() public pure {{
        // TODO: assert block.timestamp - updatedAt <= heartbeat.
        assert(true);
    }}
    function invariant_noUnapprovedExternalCall() public pure {{
        // TODO: ghost-variable count of calls to non-allowlisted targets == 0.
        assert(true);
    }}
}}
"""

ANCHOR = """// Invariant scaffold for {name}. Adapt accounts, run: anchor test
// Checks: signer constraints, PDA seeds/bump + owner program,
// CPI target program id, upgrade authority, oracle slot staleness.
import * as anchor from "@coral-xyz/anchor";
describe("{name} invariants", () => {{
  it("rejects missing signer", async () => {{ /* expect failure */ }});
  it("rejects wrong PDA / wrong owner", async () => {{ /* expect failure */ }});
  it("rejects CPI to unexpected program", async () => {{ /* expect failure */ }});
  it("upgrade authority is the expected multisig", async () => {{ /* assert */ }});
  it("rejects stale oracle price", async () => {{ /* expect failure */ }});
}});
"""

def generate(stack, name, outdir):
    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    spec = {"name": name, "stack": stack, "checks": CHECKS,
            "example": {"signer_required": True, "oracle_max_staleness_seconds": 60}}
    (out / "invariant-spec.json").write_text(json.dumps(spec, indent=2) + "\n")
    if stack == "solidity":
        (out / f"{name}Invariant.t.sol").write_text(SOLIDITY.format(name=name))
    else:
        (out / f"{name}.invariant.spec.ts").write_text(ANCHOR.format(name=name))
    return spec

def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stack", choices=["anchor", "solidity"], required=True)
    p.add_argument("--name", default="Vault"); p.add_argument("--outdir", default="invariant-out")
    a = p.parse_args(argv)
    generate(a.stack, a.name, a.outdir)
    print(f"Wrote {a.stack} scaffold for {a.name} to {a.outdir}/")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
