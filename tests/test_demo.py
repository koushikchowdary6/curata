import os
import subprocess
import sys


def test_demo_isolated_from_live_settings(tmp_path):
    env = dict(os.environ, CURATA_MODE="gmail", CURATA_DATA_DIR=str(tmp_path))
    run = subprocess.run([sys.executable, "-c", "from curata.cli import main; main()", "demo"],
                         env=env, capture_output=True, text=True, check=True, timeout=60)
    assert not list(tmp_path.iterdir())
    assert "Approval preview" in run.stdout
    assert "Send calls after denial: 0" in run.stdout
    assert "Send calls after confirmation: 1 (exact message verified)" in run.stdout
