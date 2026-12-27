import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]))
from evidence_pack import load, render, main
FIX = Path(__file__).parents[1] / "fixtures" / "scanner.json"
def test_load_json():
    f = load(FIX); assert f[0]["severity"] == "high" and f[0]["location"].endswith(":42")
def test_load_text(tmp_path):
    p = tmp_path/"o.txt"; p.write_text("[medium] Stale oracle at src/oracle.rs:9\n")
    assert load(p)[0]["title"] == "Stale oracle"
def test_bundle(tmp_path):
    assert main([str(FIX), "--outdir", str(tmp_path), "--commit", "abc123"]) == 0
    md = (tmp_path/"EVIDENCE.md").read_text()
    for s in ["Reproduction", "Invariant", "Patch checklist", "Retest", "abc123"]: assert s in md
    assert json.loads((tmp_path/"evidence.json").read_text())["findings"]
