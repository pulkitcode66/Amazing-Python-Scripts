"""Measure Text_to_speech's local operation count and run regression checks."""

import importlib.util
import json
from pathlib import Path
import platform
import statistics
import subprocess
import sys


ROOT = Path(__file__).parents[2]
TEST = ROOT / "tests" / "test_text_to_speech.py"
RESULT = Path(__file__).with_name("results.json")


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def local_operations(tts_module, message):
    events = []

    class Speech:
        def save(self, output_file):
            events.append(("save", output_file))

    def factory(*, text):
        events.append(("construct", text))
        return Speech()

    def play(output_file):
        events.append(("play", output_file))

    def remove(output_file):
        events.append(("remove", output_file))

    tts_module.Text_to_speech(message, factory, play, remove, "measurement.mp3")
    return events


def main():
    tts_module = load_module(ROOT / "Text-To-Speech" / "text-to-speech.py", "text_to_speech")
    measurements = []
    for size in (1, 16, 256):
        message = "a" * size
        repetitions = [local_operations(tts_module, message) for _ in range(5)]
        operation_counts = [len(events) for events in repetitions]
        assert all(events[0] == ("construct", message) for events in repetitions)
        assert all(events[1:] == [("save", "measurement.mp3"), ("play", "measurement.mp3"), ("remove", "measurement.mp3")] for events in repetitions)
        measurements.append(
            {
                "input_size": size,
                "repetitions": 5,
                "operation_counts": operation_counts,
                "median_operations": statistics.median(operation_counts),
                "operation_range": [min(operation_counts), max(operation_counts)],
            }
        )

    command = ["python3", str(TEST.relative_to(ROOT))]
    completed = subprocess.run(command, cwd=ROOT, text=True, capture_output=True)
    RESULT.write_text(
        json.dumps(
            {
                "command": command,
                "returncode": completed.returncode,
                "method": "CPU-only operation counts; live synthesis, disk I/O, and playback are mocked.",
                "measurements": measurements,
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
    print(f"Passed regression and operation-count checks; evidence: {RESULT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
