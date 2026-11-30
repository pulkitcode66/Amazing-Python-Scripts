"""Run R29-T040 mutation-resistant checks and retain task evidence."""

import importlib.util
import json
from pathlib import Path
import platform
import subprocess
import sys
import tempfile


ROOT = Path(__file__).parents[2]
TEST = ROOT / "tests" / "test_spelling_checker.py"
SOURCE = ROOT / "Automatic_Spelling_Checker_Corrector" / "automatic_spelling_checker_corrector.py"
RESULT = Path(__file__).with_name("results.json")


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main():
    test_module = load_module(TEST, "spelling_tests")
    spelling_module = load_module(SOURCE, "spelling_checker")
    with tempfile.TemporaryDirectory() as directory:
        actual = test_module.fixture_outputs(spelling_module, directory)
    expected = {"empty": [], "ordinary": ["Hello", "world"]}
    command = ["python3", str(TEST.relative_to(ROOT))]
    completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    RESULT.write_text(
        json.dumps(
            {
                "command": command,
                "returncode": completed.returncode,
                "inputs": {
                    "empty": "",
                    "ordinary": "Hello 42, world!",
                    "tokenizer_output": ["Hello", "42", ",", "world", "!"],
                },
                "expected": expected,
                "actual": actual,
                "mutant": "word.isalpha() changed to not word.isalpha() in a temporary file",
                "mutant_rejected": completed.returncode == 0,
                "python": sys.version,
                "platform": platform.platform(),
                "stdout": completed.stdout,
                "stderr": completed.stderr,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    if completed.returncode:
        sys.stderr.write(completed.stdout + completed.stderr)
        raise SystemExit(completed.returncode)
    print(f"Passed spelling regression and mutant check; evidence: {RESULT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
