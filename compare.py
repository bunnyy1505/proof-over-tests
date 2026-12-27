"""Run two isolated Mutmut campaigns and compare individual edits."""
import ast
import csv
import difflib
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent


def campaign(name):
    with TemporaryDirectory() as folder:
        work = Path(folder)
        (work / "tests").mkdir()
        shutil.copy(ROOT / "ledger.py", work)
        shutil.copy(ROOT / "tests" / f"test_{name}.py", work / "tests")
        (work / "tests/__init__.py").touch()
        (work / "pyproject.toml").write_text('[tool.mutmut]\nsource_paths=["ledger.py"]\n')
        subprocess.run(["mutmut", "run", "--max-children", "4"], cwd=work, check=True)
        path = work / "mutants/ledger.py"
        codes = json.loads(path.with_suffix(".py.meta").read_text())["exit_code_by_key"]
        if not codes or set(codes.values()) - {0, 1}:
            raise RuntimeError(f"Unexpected mutation results: {codes}")
        source = path.read_text()
        bodies = {f.name: ast.get_source_segment(source, f).splitlines()[1:]
                  for f in ast.walk(ast.parse(source)) if isinstance(f, ast.FunctionDef)}
        results = {}
        for key, code in codes.items():
            fn = key.split(".")[-1]
            original = fn.rsplit("_", 1)[0] + "_orig"
            diff = difflib.ndiff(bodies[original], bodies[fn])
            edit = " ".join(line[0] + " " + line[2:].strip()
                            for line in diff if line.startswith(("+ ", "- ")))
            results[key] = (edit, "caught" if code else "survived")
        return results


if __name__ == "__main__":
    subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, check=True)
    a, b = map(campaign, ["examples", "properties"])
    if a.keys() != b.keys() or any(a[k][0] != b[k][0] for k in a):
        raise RuntimeError("Mutation sets differ")
    with (ROOT / "results.csv").open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out)
        writer.writerow(["mutant", "edit", "examples", "properties"])
        for k in a:
            writer.writerow([k, a[k][0], a[k][1], b[k][1]])
    for name, suite in zip(["Examples", "Properties"], [a, b]):
        count = sum(status == "caught" for _, status in suite.values())
        print(f"{name}: {count}/{len(a)} ({count/len(a):.1%})")
