import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]))
from tx_risk import explain, render
TX = json.loads((Path(__file__).parents[1]/"fixtures"/"tx-sim.json").read_text())
def test_critical_first():
    r = explain(TX); assert r["verdict"] == "critical" and len(r["risks"]) == 3
def test_indonesian():
    assert "tanpa batas" in render(explain(TX, "id"), "id")
def test_clean_tx():
    assert explain({"chain":"evm","movements":[]})["verdict"] == "info"
