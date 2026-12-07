"""Compare the new offline build with a supplied baseline revision.

Run manually from a checkout containing the baseline:
python tests/check_refactor_equivalence.py <baseline-commit>
This is a migration check, not an ordinary test dependency on Git history.
"""
from pathlib import Path
import subprocess
import sys
import types
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(ROOT / "tests"))

import free_open_intelligence as current
from test_free_open_intelligence import FreeIntelligenceTests, T


def run_fixture(module):
    fixture = FreeIntelligenceTests("test_full_four_plane_no_network")
    fixture.setUp()
    try:
        with patch("urllib.request.urlopen", side_effect=AssertionError("unexpected network request")):
            manifest, coverage = module.build(fixture.root, cutoff=T, network=False)
        out = fixture.root / "docs" / "intelligence"
        files = {str(p.relative_to(out)): p.read_bytes()
                 for p in out.rglob("*") if p.is_file()}
        return manifest, coverage, files
    finally:
        fixture.tearDown()


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: check_refactor_equivalence.py <baseline-commit>")
    revision = sys.argv[1]
    source = subprocess.check_output(
        ["git", "show", revision + ":src/free_open_intelligence.py"], cwd=ROOT, text=True)
    baseline = types.ModuleType("legacy_free_open_intelligence")
    baseline.__file__ = str(ROOT / "src" / "free_open_intelligence.py")
    baseline.__package__ = ""
    exec(compile(source, baseline.__file__, "exec"), baseline.__dict__)
    old_manifest, old_coverage, old_files = run_fixture(baseline)
    new_manifest, new_coverage, new_files = run_fixture(current)
    assert old_manifest == new_manifest, "manifest changed"
    assert old_coverage == new_coverage, "coverage changed"
    assert old_files.keys() == new_files.keys(), "output paths changed"
    different = [name for name in old_files if old_files[name] != new_files[name]]
    assert not different, f"byte-different outputs: {different}"
    print(f"PASS: baseline/new manifest, coverage and {len(old_files)} generated files identical.")


if __name__ == "__main__":
    main()
