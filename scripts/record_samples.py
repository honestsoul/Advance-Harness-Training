"""Instructor only, run once with a working key before the workshop.

Records full eval runs for the starter and the reference so that anyone whose
key fails on the day can still open real results and compare them.

    uv run python scripts/record_samples.py
"""

import subprocess
import sys

for agent, label in [("checkpoints/00_starter", "sample_baseline"), ("reference", "sample_reference")]:
    subprocess.run([sys.executable, "scripts/run_eval.py", "--agent", agent, "--label", label, "--pause", "2"], check=True)
subprocess.run([sys.executable, "scripts/compare_runs.py", "sample_baseline", "sample_reference"], check=True)
