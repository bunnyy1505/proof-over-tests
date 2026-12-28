"""Export the exact Mutmut changes and reference report for the portable UI.

Regenerate on Linux/WSL with the pinned requirements.txt installed, after
running compare.py. Mutmut 3.10.0 stores the individual generated functions
in mutants/ledger.py. Export only the changed lines, without its trampoline.
"""
import ast
import csv
import difflib
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def build():
    (ROOT / "dashboard").mkdir(exist_ok=True)
    source = (ROOT / "ledger.py").read_text(encoding="utf-8")
    original = source.splitlines(keepends=True)
    methods = {node.name: node for node in ast.walk(ast.parse(source))
               if isinstance(node, ast.FunctionDef)}
    with (ROOT / "results.csv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))

    with TemporaryDirectory() as folder:
        work = Path(folder)
        (work / "tests").mkdir()
        shutil.copy(ROOT / "ledger.py", work)
        shutil.copy(ROOT / "tests/test_examples.py", work / "tests")
        (work / "tests/__init__.py").touch()
        (work / "pyproject.toml").write_text('[tool.mutmut]\nsource_paths=["ledger.py"]\n')
        subprocess.run(["mutmut", "run", "--max-children", "4"], cwd=work, check=True)
        generated = (work / "mutants/ledger.py").read_text(encoding="utf-8")
        lines = generated.splitlines(keepends=True)
        nodes = {node.name: node for node in ast.walk(ast.parse(generated))
                 if isinstance(node, ast.FunctionDef)}
        ids = json.loads((work / "mutants/ledger.py.meta").read_text())["exit_code_by_key"]
        if set(ids) != {row["mutant"] for row in rows}:
            raise RuntimeError("Reference results and generated mutant IDs differ.")

    corpus = []
    for row in rows:
        name = row["mutant"].split(".")[-1]
        method = name.split("ǁ")[-1].split("__mutmut_")[0]
        node, mutant = methods[method], nodes[name]
        old = original[node.lineno - 1:node.end_lineno]
        new = lines[mutant.lineno - 1:mutant.end_lineno]
        new[0] = new[0].replace(name, method, 1)
        patches = []
        for op, a, b, c, d in difflib.SequenceMatcher(None, old, new, autojunk=False).get_opcodes():
            if op != "equal":
                patches.append({"line": node.lineno + a, "remove": b - a,
                                "replacement": "".join(new[c:d])})
        if not patches:
            raise RuntimeError(f"No edited lines for {name}")
        corpus.append({"mutant": row["mutant"], "edit": row["edit"], "patches": patches})
        if ("caught" if ids[row["mutant"]] == 1 else "survived") != row["examples"]:
            raise RuntimeError(f"Reference example score changed for {name}")

    data = {"source_sha256": hashlib.sha256(source.encode()).hexdigest(),
            "generator": "Mutmut 3.10.0", "mutations": corpus}
    (ROOT / "dashboard/mutations.json").write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    rules = [line.split(". ", 1)[1] for line in (ROOT / "SPEC.md").read_text(encoding="utf-8").splitlines()
             if line.split(". ", 1)[0].isdigit()]
    reference = {"rows": rows, "rules": rules}
    (ROOT / "dashboard/reference.js").write_text(
        "window.REFERENCE = " + json.dumps(reference, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8")


if __name__ == "__main__":
    build()
    from build_dashboard_report import build as build_offline_report
    build_offline_report()
