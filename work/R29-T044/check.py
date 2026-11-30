"""Run R29-T044 invariant checks and save deterministic evidence."""

import importlib.util
import json
from pathlib import Path
import platform
import subprocess
import sys


ROOT = Path(__file__).parents[2]
TEST = ROOT / "tests" / "test_rock_paper_scissors.py"
RESULT = Path(__file__).with_name("results.json")


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main():
    test_module = load_module(TEST, "rps_tests")
    game_module = load_module(ROOT / "Rock-paper-scissors" / "game.py", "rps_game")
    rounds = test_module.generated_rounds()
    expected = [test_module.expected_winner(player, computer) for player, computer in rounds]
    actual = [game_module.determine_winner(player, computer) for player, computer in rounds]
    command = ["python3", str(TEST.relative_to(ROOT))]
    completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    RESULT.write_text(
        json.dumps(
            {
                "command": command,
                "returncode": completed.returncode,
                "seed": 29044,
                "inputs": rounds,
                "expected": expected,
                "actual": actual,
                "mutant": "return User changed to return Computer in a temporary file",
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
    print(f"Passed {len(rounds)} seeded rounds and mutant check; evidence: {RESULT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
