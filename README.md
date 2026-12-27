# Proof Over Tests
How much can six passing examples miss? This Python experiment compares example-based and generated tests of a small payment ledger. Both suites and the implementation were AI-authored in the same session. The numbered contract in SPEC.md maps to tests 01–12.

## Reproduce on Linux or Windows via Ubuntu WSL
Extract the archive and open a terminal in the proof directory. Use Python 3.12 with venv installed. Mutmut needs a Unix environment.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python compare.py
```

Run just the clean tests with `python -m pytest -v`. For native Windows, install only pytest and hypothesis from the listed versions for this step.
