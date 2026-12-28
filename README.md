# Proof Over Tests

**Can passing tests still miss bugs?** All 18 tests passed on the original payment ledger. Then we changed the code 47 ways to see which mistakes the tests would catch.

AI wrote the Python ledger and both sets of tests.

## A bug the example tests missed

You have ₹500. The ledger should reject a payment only when you try to spend more than ₹500. What happens if we change `>` to `>=`?

| Payment | Original check `amount > balance` | Changed check `amount >= balance` |
|---|---|---|
| ₹300 | Allowed | Allowed |
| ₹500 | Allowed | **Rejected by mistake** |
| ₹600 | Rejected | Rejected |

All six example tests missed this bug. The [full-balance test](tests/test_properties.py) caught it by checking that you can spend exactly what you have.

## How it works

1. Six [example tests](tests/test_examples.py) check specific transfers using fixed amounts.
2. Twelve [property tests](tests/test_properties.py) use Hypothesis to generate inputs and check the [ledger rules](SPEC.md). One rule says the total money across accounts must stay the same after every transfer.
3. Mutmut changes the [ledger code](ledger.py) one small edit at a time. Each edit is called a **mutation**. Both sets of tests run against the same mutations. A test catches a mutation if the change makes it fail.

## Results

All 18 tests passed on the original code. The property tests caught **seven more mutations** than the example tests.

| Test suite | Mutations caught | Detection rate |
|---|---:|---:|
| 6 example tests | 22 of 47 | 46.8% |
| 12 property tests | 29 of 47 | 61.7% |

The 18 changes both suites missed only affected error messages. The rules leave the exact wording open. These results apply to this ledger, and the property tests ran more cases.

[See all 47 changes and which tests caught them](results.csv)

## Run it yourself

Use Python 3.12 on Linux or Ubuntu through WSL on Windows.

```bash
git clone https://github.com/bunnyy1505/proof-over-tests.git
cd proof-over-tests
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python compare.py
```

The last command runs both suites, prints the scores, and updates `results.csv`. To run only the original tests, use `python -m pytest -v`.
