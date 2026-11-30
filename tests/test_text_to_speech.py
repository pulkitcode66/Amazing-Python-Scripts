"""Regression checks for Text_to_speech with external I/O replaced by spies."""

import importlib.util
import inspect
from pathlib import Path
import unittest


SOURCE = Path(__file__).parents[1] / "Text-To-Speech" / "text-to-speech.py"
SPEC = importlib.util.spec_from_file_location("text_to_speech", SOURCE)
TTS = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(TTS)


class Spies:
    def __init__(self):
        self.events = []

    def factory(self, *, text):
        self.events.append(("construct", text))
        return self

    def save(self, output_file):
        self.events.append(("save", output_file))

    def play(self, output_file):
        self.events.append(("play", output_file))

    def remove(self, output_file):
        self.events.append(("remove", output_file))


def run_with_spies(message):
    spies = Spies()
    TTS.Text_to_speech(message, spies.factory, spies.play, spies.remove, "test.mp3")
    return spies.events


class TextToSpeechTests(unittest.TestCase):
    def test_smallest_and_ordinary_messages_have_explicit_effects(self):
        source_line = inspect.getsourcelines(TTS.Text_to_speech)[1]
        self.assertEqual(
            run_with_spies("a"),
            [("construct", "a"), ("save", "test.mp3"), ("play", "test.mp3"), ("remove", "test.mp3")],
            f"Source line {source_line} establishes the injectable external-I/O contract.",
        )
        self.assertEqual(
            run_with_spies("hello world"),
            [("construct", "hello world"), ("save", "test.mp3"), ("play", "test.mp3"), ("remove", "test.mp3")],
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
