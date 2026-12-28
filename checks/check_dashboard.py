"""End-to-end dashboard runner smoke test.

Run explicitly with the UI dependencies installed:
    python checks/check_dashboard.py

The original pytest suites remain independent from these integration checks.
"""
import csv
import json
from pathlib import Path
import subprocess
import sys
import time
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def main():
    with (ROOT / "results.csv").open(encoding="utf-8", newline="") as file:
        expected = list(csv.DictReader(file))
    reference = (ROOT / "dashboard/reference.js").read_text(encoding="utf-8")
    assert json.loads(reference.removeprefix("window.REFERENCE = ").strip().removesuffix(";"))["rows"] == expected

    process = subprocess.Popen(
        [sys.executable, str(ROOT / "dashboard_server.py"), "--no-browser"],
        cwd=ROOT, text=True, encoding="utf-8",
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    )
    try:
        line = process.stdout.readline().strip()
        assert line.startswith("Proof Over Tests is ready at "), line
        url = line.split()[-1].rstrip("/")

        def state():
            with urlopen(url + "/api/state", timeout=5) as response:
                return json.load(response)

        assert state()["status"] == "idle"
        with urlopen(url + "/", timeout=5) as response:
            assert b"Verification dashboard" in response.read()

        def start(origin):
            try:
                request = Request(url + "/api/run", method="POST", headers={"Origin": origin})
                with urlopen(request, timeout=5) as response:
                    return response.status
            except HTTPError as exc:
                return exc.code

        assert start("https://invalid.example") == 403
        assert start(url) == 202
        assert start(url) == 409
        deadline = time.monotonic() + 240
        while time.monotonic() < deadline:
            result = state()
            if result["status"] in ("complete", "error"):
                break
            time.sleep(.5)
        else:
            raise TimeoutError("Verification did not complete in four minutes.")
        assert result["status"] == "complete", result
        assert result["rows"] == expected, "Portable replay differs from the saved Mutmut report."
        assert result["done"] == result["total"] == len(expected)
        print(f"Dashboard passed end-to-end checks. All {len(expected)} mutation outcomes match.")
    finally:
        process.terminate()
        process.wait(timeout=10)


if __name__ == "__main__":
    main()
