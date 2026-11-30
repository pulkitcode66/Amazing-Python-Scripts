"""Mutation-resistant checks for ``readTextFile``."""

import importlib.util
import inspect
from pathlib import Path
import tempfile
import unittest


SOURCE = Path(__file__).parents[1] / "Automatic_Spelling_Checker_Corrector" / "automatic_spelling_checker_corrector.py"


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


SPELLING = load_module(SOURCE, "spelling_checker")


def fixture_outputs(module, directory):
    empty = Path(directory) / "empty.txt"
    ordinary = Path(directory) / "ordinary.txt"
    empty.write_text("", encoding="utf-8")
    ordinary.write_text("Hello 42, world!", encoding="utf-8")
    return {
        "empty": module.readTextFile(empty, tokenizer=lambda text: []),
        "ordinary": module.readTextFile(
            ordinary,
            tokenizer=lambda text: ["Hello", "42", ",", "world", "!"],
        ),
    }


class ReadTextFileTests(unittest.TestCase):
    def test_literal_empty_and_ordinary_file_outputs(self):
        source_line = inspect.getsourcelines(SPELLING.readTextFile)[1]
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(
                fixture_outputs(SPELLING, directory),
                {"empty": [], "ordinary": ["Hello", "world"]},
                f"Source line {source_line} defines the readable-file and tokenizer preconditions.",
            )

    def test_alpha_filter_mutant_fails_the_same_named_assertion(self):
        mutant_source = SOURCE.read_text(encoding="utf-8").replace("if word.isalpha()", "if not word.isalpha()", 1)
        with tempfile.TemporaryDirectory() as directory:
            mutant_path = Path(directory) / "spelling_mutant.py"
            mutant_path.write_text(mutant_source, encoding="utf-8")
            mutant = load_module(mutant_path, "spelling_mutant")
            with self.assertRaises(AssertionError):
                self.assertEqual(
                    fixture_outputs(mutant, directory),
                    {"empty": [], "ordinary": ["Hello", "world"]},
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
