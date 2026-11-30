"""Run R29-T042 checks and retain their reproducible evidence."""

import importlib.util
import json
from pathlib import Path
import platform
import subprocess
import sys


ROOT = Path(__file__).parents[2]
TEST = ROOT / "tests" / "test_real_estate_webscrapper.py"
SOURCE = ROOT / "Real Estate Webscrapper" / "real_estate_webscrapper.py"
RESULT = Path(__file__).with_name("results.json")


def load_source():
    spec = importlib.util.spec_from_file_location("real_estate_webscrapper", SOURCE)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    module = load_source()
    test_module_spec = importlib.util.spec_from_file_location("listing_tests", TEST)
    test_module = importlib.util.module_from_spec(test_module_spec)
    test_module_spec.loader.exec_module(test_module)

    inputs = {"empty_cards": [], "ordinary_card": "StandardListing literal fields in tests/test_real_estate_webscrapper.py"}
    expected = {"empty_cards": [], "ordinary_card": [test_module.ORDINARY_EXPECTED]}
    actual = {
        "empty_cards": module.parse_listing_cards([]),
        "ordinary_card": module.parse_listing_cards([test_module.StandardListing()]),
    }
    command = ["python3", str(TEST.relative_to(ROOT))]
    completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    RESULT.write_text(
        json.dumps(
            {
                "command": command,
                "returncode": completed.returncode,
                "inputs": inputs,
                "expected": expected,
                "actual": actual,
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
    print(f"Passed focused boundary checks; evidence: {RESULT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
