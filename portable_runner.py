"""Execute the exported Mutmut corpus using fresh pytest processes.

Runs on Windows as well as Unix. Use compare.py on Unix to generate and test
new mutants. This runner replays the exact exported changes, so it refuses to
test a corpus against a different ledger source.
"""
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def load_corpus():
    source = (ROOT / "ledger.py").read_text(encoding="utf-8")
    corpus = json.loads((ROOT / "dashboard/mutations.json").read_text(encoding="utf-8"))
    if hashlib.sha256(source.encode()).hexdigest() != corpus["source_sha256"]:
        raise RuntimeError("Ledger has changed. Regenerate the Mutmut corpus before running.")
    mutations = corpus["mutations"]
    if not mutations or len({m["mutant"] for m in mutations}) != len(mutations):
        raise RuntimeError("Mutation corpus is empty or contains duplicate IDs.")
    return source, mutations


def apply_mutation(source, mutation):
    lines = source.splitlines(keepends=True)
    for patch in sorted(mutation["patches"], key=lambda p: p["line"], reverse=True):
        start, count = patch["line"] - 1, patch["remove"]
        if start < 0 or count < 0 or start + count > len(lines):
            raise RuntimeError("Invalid patch location in mutation corpus.")
        lines[start:start + count] = patch["replacement"].splitlines(keepends=True)
    return "".join(lines)


def check_suite(work, name):
    env = os.environ.copy()
    for key in ("PYTEST_ADDOPTS", "PYTHONPATH", "PYTEST_PLUGINS"):
        env.pop(key, None)
    env.update(PYTHONIOENCODING="utf-8", PYTEST_DISABLE_PLUGIN_AUTOLOAD="1")
    completed = subprocess.run(
        [sys.executable, "-B", "-m", "pytest", "-q", "-p", "no:cacheprovider",
         f"tests/test_{name}.py"],
        cwd=work, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        text=True, encoding="utf-8", errors="replace", timeout=90,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    if completed.returncode not in (0, 1):
        raise RuntimeError(f"{name} runner error ({completed.returncode}):\n{completed.stdout[-1800:]}")
    return "caught" if completed.returncode == 1 else "survived", completed.stdout.strip()


def evaluate(source):
    with TemporaryDirectory(prefix="proof-check-") as folder:
        work = Path(folder)
        (work / "ledger.py").write_text(source, encoding="utf-8")
        (work / "tests").mkdir()
        for name in ("__init__.py", "test_examples.py", "test_properties.py"):
            shutil.copy(ROOT / "tests" / name, work / "tests" / name)
        return {name: check_suite(work, name) for name in ("examples", "properties")}


def run_verification(report, workers=4):
    """Call report(completed, total, message, optional_row) during execution."""
    source, mutations = load_corpus()
    total = len(mutations)
    report(0, total, "Checking both suites on the original ledger…", None)
    baseline = evaluate(source)
    for name, (status, log) in baseline.items():
        if status != "survived":
            raise RuntimeError(f"Clean {name} suite failed:\n{log[-1800:]}")
    report(0, total, "Original ledger passed both suites. Testing mutations…", None)

    def run_one(mutation):
        outcomes = evaluate(apply_mutation(source, mutation))
        return {"mutant": mutation["mutant"], "edit": mutation["edit"],
                **{name: status for name, (status, _) in outcomes.items()}}

    indexed = {}
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {pool.submit(run_one, mutation): i for i, mutation in enumerate(mutations)}
        for future in as_completed(futures):
            index = futures[future]
            row = future.result()
            indexed[index] = row
            report(len(indexed), total, f"Checked {row['mutant'].split('ǁ')[-1]}", row)
    return [indexed[i] for i in range(total)]


if __name__ == "__main__":
    rows = run_verification(lambda done, total, msg, row: print(f"{done}/{total} {msg}"))
    for name in ("examples", "properties"):
        caught = sum(row[name] == "caught" for row in rows)
        print(f"{name}: {caught}/{len(rows)} ({caught/len(rows):.1%})")
