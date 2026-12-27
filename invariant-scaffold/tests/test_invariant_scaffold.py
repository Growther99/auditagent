import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]))
from invariant_scaffold import generate, CHECKS
def test_anchor(tmp_path):
    generate("anchor", "Vault", tmp_path)
    t = (tmp_path/"Vault.invariant.spec.ts").read_text()
    for s in ["signer", "PDA", "CPI", "upgrade authority", "oracle"]: assert s in t
def test_solidity(tmp_path):
    generate("solidity", "Vault", tmp_path)
    assert "invariant_oraclePriceIsFresh" in (tmp_path/"VaultInvariant.t.sol").read_text()
    assert json.loads((tmp_path/"invariant-spec.json").read_text())["checks"] == CHECKS
