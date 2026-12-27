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

## Observed results
All 18 tests passed before mutation. compare.py copies one suite at a time into a fresh temporary project, runs Mutmut and checks matching mutation IDs and edits before replacing results.csv. A caught mutation means the suite failed after one edit. The runner expects the pinned Mutmut metadata format and stops on unexpected status codes.

| Suite | Caught | Survived | Raw score |
|---|---:|---:|---:|
| Six examples | 22 | 25 | 46.8% |
| Twelve Hypothesis properties | 29 | 18 | 61.7% |

Filter results.csv for examples = survived and properties = caught. The seven rows include altered opening validation, a lost journal payload, zero and one paise boundaries, and a rejected full-balance payment. All 18 common survivors change only ValueError arguments. The contract leaves message text unspecified. These edits remain in both raw denominators.

## Two-minute demo
1. Run the clean tests. In ledger.py change the overdraft check from > to >=.
2. Run `python -m pytest -q tests/test_examples.py`. The examples still pass.
3. Run `python -m pytest -q tests/test_properties.py -k boundary`. A balance of one paise and a payment of one paise expose the defect.
4. Restore > before running compare.py.

Hypothesis uses deterministic generation with up to 32 cases per property. Mutmut runs multiple unittest instances in one process, so the differing-executors check is suppressed for these stateless tests. The suites have unequal sizes and execution budgets. This measures detection on one implementation, not general superiority or formal correctness. The ledger assumes sequential calls and has no persistent storage.
