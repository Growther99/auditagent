#!/usr/bin/env python3
"""Stdlib runner for module tests (pytest-compatible test files, no pytest needed)."""
import importlib.util, inspect, pathlib, sys, tempfile
ROOT = pathlib.Path(__file__).resolve().parents[1]
def main():
    n = 0
    for p in sorted(ROOT.glob("*/tests/test_*.py")):
        spec = importlib.util.spec_from_file_location(p.stem + "_" + p.parent.parent.name.replace("-", "_"), p)
        m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
        for name, fn in inspect.getmembers(m, inspect.isfunction):
            if name.startswith("test_"):
                if "tmp_path" in inspect.signature(fn).parameters:
                    with tempfile.TemporaryDirectory() as d: fn(pathlib.Path(d))
                else: fn()
                n += 1; print("PASS", p.parent.parent.name, name)
    print(n, "module tests passed")
    return 0 if n else 1
if __name__ == "__main__":
    sys.exit(main())
