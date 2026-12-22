"""Ephemeral GitHub runner only. No repository or organization secrets required."""
import os
import secrets
import subprocess
import sys

from .deploy import stack


def run():
    if os.environ.get("GITHUB_ACTIONS") != "true" or stack.OUT.exists():
        raise SystemExit("requires an empty GitHub Actions runner workspace")
    password = secrets.token_urlsafe(24)
    stack.OUT.mkdir(mode=0o700)
    stack.generate(password)
    subprocess.run([sys.executable, "-m", "portal.deploy.stack"], check=True)
    for module in ["portal.browser", "portal.acceptance"]:
        subprocess.run([sys.executable, "-m", module], check=True,
                       env={**os.environ, "PLANT_TEST_PASSWORD": password})


if __name__ == "__main__":
    run()
