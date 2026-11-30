"""Run R29-T043's reference comparison and save its evidence."""

import importlib.util
import json
from pathlib import Path
import platform
import subprocess
import sys


ROOT = Path(__file__).parents[2]
TEST = ROOT / "tests" / "test_pose_estimation.py"
RESULT = Path(__file__).with_name("results.json")


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def main():
    test_module = load_module(TEST, "pose_tests")
    pose_module = load_module(ROOT / "Pose_Estimation_Using_OpenCV" / "PoseEstimation.py", "pose_estimation")
    actual = [
        pose_module.landmark_to_pixel(test_module.Landmark(x, y), image_shape)
        for (x, y), image_shape, _ in test_module.CASES
    ]
    expected = [expected for _, _, expected in test_module.CASES]
    command = ["python3", str(TEST.relative_to(ROOT))]
    completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    RESULT.write_text(
        json.dumps(
            {
                "command": command,
                "returncode": completed.returncode,
                "inputs": test_module.CASES,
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
    print(f"Passed {len(test_module.CASES)} reference cases; evidence: {RESULT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
