"""Reproduce the whole submission with one command."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def run(*cmd):
    print("\n$", " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=ROOT, check=True)


run(sys.executable, "data/generate.py")
with open(ROOT / "results" / "test_report.txt", "w") as f:
    subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, check=True, stdout=f)
print((ROOT / "results" / "test_report.txt").read_text().splitlines()[-1])
if "--quick" not in sys.argv:
    run(sys.executable, "bench/environment.py")
    run(sys.executable, "bench/run_benchmarks.py")
run(sys.executable, "bench/plots.py")
run(sys.executable, "bench/diagram.py")
run("sh", "docs/build_pdfs.sh")
