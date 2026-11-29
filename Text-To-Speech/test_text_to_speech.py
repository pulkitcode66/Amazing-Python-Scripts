import importlib.util
import os
import sys
import types
import unittest
from pathlib import Path
from unittest.mock import MagicMock


class TestTextToSpeech(unittest.TestCase):
    def test_text_to_speech_regression(self):
        target = Path(__file__).resolve().parent / "text-to-speech.py"

        mock_tk = types.ModuleType("tkinter")
        mock_entry = MagicMock()
        mock_entry.get.return_value = "Regression test message"
        mock_tk.Tk = MagicMock(return_value=MagicMock())
        mock_tk.Label = MagicMock()
        mock_tk.StringVar = MagicMock(return_value=MagicMock())
        mock_tk.Entry = MagicMock(return_value=mock_entry)
        mock_tk.Button = MagicMock()

        mock_gtts_mod = types.ModuleType("gtts")
        mock_speech = MagicMock()
        mock_gtts_cls = MagicMock(return_value=mock_speech)
        mock_gtts_mod.gTTS = mock_gtts_cls

        mock_playsound_mod = types.ModuleType("playsound")
        mock_playsound_fn = MagicMock()
        mock_playsound_mod.playsound = mock_playsound_fn

        sys.modules["tkinter"] = mock_tk
        sys.modules["gtts"] = mock_gtts_mod
        sys.modules["playsound"] = mock_playsound_mod

        spec = importlib.util.spec_from_file_location("tts_script", target)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        mock_os = MagicMock(wraps=os)
        mock_os.remove = MagicMock()
        mod.os = mock_os

        result = mod.Text_to_speech()

        self.assertIsNone(result)
        mock_gtts_cls.assert_called_once_with(text="Regression test message")
        mock_speech.save.assert_called_once_with("Data.mp3")
        mock_playsound_fn.assert_called_once_with("Data.mp3")
        mock_os.remove.assert_called_once_with("Data.mp3")


if __name__ == "__main__":
    unittest.main()
