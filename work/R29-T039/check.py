#!/usr/bin/env python3
"""Focused correctness and complexity scaling runner for Task R29-T039."""

import importlib.metadata
import importlib.util
import json
import os
import platform
import random
import statistics
import string
import sys
import time
import types
from pathlib import Path
from unittest.mock import MagicMock

REPO_ROOT = Path(__file__).resolve().parents[2]
TARGET_PATH = REPO_ROOT / "Text-To-Speech" / "text-to-speech.py"
OUTPUT_DIR = Path(__file__).resolve().parent


def load_module_with_mocks():
    """Import Text-To-Speech/text-to-speech.py with all external I/O and GUI mocked."""
    # Mock tkinter so lines 9-29 and line 59 (root.mainloop) do not open a GUI or block.
    mock_tk = types.ModuleType("tkinter")
    mock_root = MagicMock(name="Tk")
    mock_entry = MagicMock(name="Entry")
    mock_string_var = MagicMock(name="StringVar")

    mock_tk.Tk = MagicMock(return_value=mock_root)
    mock_tk.Label = MagicMock()
    mock_tk.StringVar = MagicMock(return_value=mock_string_var)
    mock_tk.Entry = MagicMock(return_value=mock_entry)
    mock_tk.Button = MagicMock()

    # Mock gtts and playsound so lines 36-38 perform zero network or audio I/O.
    mock_gtts_mod = types.ModuleType("gtts")
    mock_speech_obj = MagicMock(name="gTTSInstance")
    mock_gtts_cls = MagicMock(name="gTTS", return_value=mock_speech_obj)
    mock_gtts_mod.gTTS = mock_gtts_cls

    mock_playsound_mod = types.ModuleType("playsound")
    mock_playsound_fn = MagicMock(name="playsound")
    mock_playsound_mod.playsound = mock_playsound_fn

    sys.modules["tkinter"] = mock_tk
    sys.modules["gtts"] = mock_gtts_mod
    sys.modules["playsound"] = mock_playsound_mod

    spec = importlib.util.spec_from_file_location("text_to_speech_mod", TARGET_PATH)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)

    # Mock module.os.remove so line 39 does not require a real Data.mp3 file on disk.
    mock_os = MagicMock(wraps=os)
    mock_os.remove = MagicMock(name="os.remove")
    module.os = mock_os

    return module, mock_entry, mock_gtts_cls, mock_speech_obj, mock_playsound_fn, mock_os.remove


def verify_fixtures(module, mock_entry, mock_gtts_cls, mock_speech_obj, mock_playsound_fn, mock_os_remove):
    """Run literal smallest-valid and ordinary fixtures tied to exact source lines."""
    fixture_results = []

    # Precondition Line Map in Text-To-Speech/text-to-speech.py:
    # - Line 28: `entry_field = Entry(...)` establishes global widget accessed by `entry_field.get()`.
    # - Line 34: `def Text_to_speech():` defines zero-argument public callable returning None.
    # - Line 35: `Message = entry_field.get()` extracts input string `Message` (must be non-empty string for gTTS).
    # - Line 36: `speech = gTTS(text=Message)` requires `text` to be a non-empty string (gTTS raises AssertionError on empty/whitespace text).
    # - Line 37: `speech.save('Data.mp3')` saves output to literal filename `'Data.mp3'`.
    # - Line 38: `playsound('Data.mp3')` plays literal filename `'Data.mp3'`.
    # - Line 39: `os.remove('Data.mp3')` deletes literal temporary file `'Data.mp3'`.

    fixtures = [
        {
            "name": "smallest_valid_input",
            "precondition_lines": [28, 34, 35, 36, 37, 38, 39],
            "literal_input": "a",
            "expected": {
                "return_value": None,
                "gtts_text_arg": "a",
                "save_path": "Data.mp3",
                "playsound_path": "Data.mp3",
                "remove_path": "Data.mp3",
                "call_counts": {"gTTS": 1, "save": 1, "playsound": 1, "remove": 1},
            },
        },
        {
            "name": "ordinary_input",
            "precondition_lines": [28, 34, 35, 36, 37, 38, 39],
            "literal_input": "Hello, welcome to Text to Speech!",
            "expected": {
                "return_value": None,
                "gtts_text_arg": "Hello, welcome to Text to Speech!",
                "save_path": "Data.mp3",
                "playsound_path": "Data.mp3",
                "remove_path": "Data.mp3",
                "call_counts": {"gTTS": 1, "save": 1, "playsound": 1, "remove": 1},
            },
        },
    ]

    for fx in fixtures:
        mock_gtts_cls.reset_mock()
        mock_speech_obj.reset_mock()
        mock_playsound_fn.reset_mock()
        mock_os_remove.reset_mock()

        mock_entry.get.return_value = fx["literal_input"]
        ret = module.Text_to_speech()

        actual = {
            "return_value": ret,
            "gtts_text_arg": mock_gtts_cls.call_args.kwargs.get("text") if mock_gtts_cls.call_args else None,
            "save_path": mock_speech_obj.save.call_args.args[0] if mock_speech_obj.save.call_args else None,
            "playsound_path": mock_playsound_fn.call_args.args[0] if mock_playsound_fn.call_args else None,
            "remove_path": mock_os_remove.call_args.args[0] if mock_os_remove.call_args else None,
            "call_counts": {
                "gTTS": mock_gtts_cls.call_count,
                "save": mock_speech_obj.save.call_count,
                "playsound": mock_playsound_fn.call_count,
                "remove": mock_os_remove.call_count,
            },
        }

        assert actual == fx["expected"], f"Fixture {fx['name']} failed: expected {fx['expected']}, got {actual}"
        fixture_results.append(
            {
                "name": fx["name"],
                "precondition_lines": fx["precondition_lines"],
                "input": fx["literal_input"],
                "expected": fx["expected"],
                "actual": actual,
                "passed": True,
            }
        )

    return fixture_results


def run_scaling_experiment(module, mock_entry, mock_gtts_cls, mock_speech_obj, mock_playsound_fn, mock_os_remove):
    """Measure CPU-only wrapper scaling across 3 increasing sizes x 5 repetitions with fixed seed."""
    rng = random.Random(42)
    sizes = [10, 100, 1000]  # n = len(Message) in characters
    repetitions = 5
    measurements = []

    for n in sizes:
        samples_ns = []
        for rep in range(repetitions):
            # Fresh input per repetition with fixed seed
            fresh_text = "".join(rng.choices(string.ascii_letters + " ", k=n))
            mock_entry.get.return_value = fresh_text

            mock_gtts_cls.reset_mock()
            mock_speech_obj.reset_mock()
            mock_playsound_fn.reset_mock()
            mock_os_remove.reset_mock()

            # Timed interval: pure Python wrapper execution only
            t0 = time.perf_counter_ns()
            ret = module.Text_to_speech()
            t1 = time.perf_counter_ns()

            # Correctness check strictly outside timed interval
            assert ret is None
            assert mock_gtts_cls.call_args.kwargs.get("text") == fresh_text
            assert mock_speech_obj.save.call_args.args == ("Data.mp3",)
            assert mock_playsound_fn.call_args.args == ("Data.mp3",)
            assert mock_os_remove.call_args.args == ("Data.mp3",)

            samples_ns.append(t1 - t0)

        med_ns = statistics.median(samples_ns)
        range_ns = max(samples_ns) - min(samples_ns)
        measurements.append(
            {
                "input_size_n_chars": n,
                "repetitions": repetitions,
                "operation_counts_per_call": {
                    "entry_get": 1,
                    "gTTS_init": 1,
                    "mp3_save": 1,
                    "playsound": 1,
                    "os_remove": 1,
                },
                "samples_ns": samples_ns,
                "median_ns": med_ns,
                "range_ns": range_ns,
            }
        )

    return {
        "input_size_variable": "n = len(Message) (number of characters in entry_field)",
        "seed": 42,
        "repetitions_per_size": repetitions,
        "measurements": measurements,
    }


def get_tool_versions():
    versions = {
        "python": sys.version,
        "platform": platform.platform(),
    }
    for pkg in ("gTTS", "playsound", "pytest"):
        try:
            versions[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            versions[pkg] = "not-installed"
    return versions


def main():
    try:
        module, mock_entry, mock_gtts_cls, mock_speech_obj, mock_playsound_fn, mock_os_remove = load_module_with_mocks()
        fixtures = verify_fixtures(
            module, mock_entry, mock_gtts_cls, mock_speech_obj, mock_playsound_fn, mock_os_remove
        )
        scaling = run_scaling_experiment(
            module, mock_entry, mock_gtts_cls, mock_speech_obj, mock_playsound_fn, mock_os_remove
        )

        report = {
            "task": "R29-T039",
            "target": "Text-To-Speech/text-to-speech.py::Text_to_speech",
            "status": "PASS",
            "tool_versions": get_tool_versions(),
            "fixtures": fixtures,
            "scaling_experiment": scaling,
        }

        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        out_file = OUTPUT_DIR / "results.json"
        out_file.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

        print("R29-T039 checks passed.")
        for row in scaling["measurements"]:
            print(
                f"  n={row['input_size_n_chars']:>4} chars | "
                f"median={row['median_ns']} ns | range={row['range_ns']} ns | "
                f"ops=5 fixed external calls"
            )
        print(f"Saved evidence to {out_file}")
        sys.exit(0)
    except Exception as exc:
        print(f"R29-T039 check FAILED: {exc}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
