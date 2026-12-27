"""Run two isolated Mutmut campaigns and compare individual edits."""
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
        return codes


if __name__ == "__main__":
    subprocess.run([sys.executable, "-m", "pytest", "-q"], cwd=ROOT, check=True)
    a, b = map(campaign, ["examples", "properties"])
    print("Examples", a)
    print("Properties", b)
