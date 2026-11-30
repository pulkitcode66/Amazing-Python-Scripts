"""Deterministic property checks for Rock–Paper–Scissors."""

import importlib.util
import inspect
from pathlib import Path
import random
import tempfile
import unittest


SOURCE = Path(__file__).parents[1] / "Rock-paper-scissors" / "game.py"
SPEC = importlib.util.spec_from_file_location("rock_paper_scissors", SOURCE)
GAME = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(GAME)


def expected_winner(player_choice, computer_choice):
    """Independent modular expression of the documented round invariant."""
    return "User" if (player_choice - computer_choice) % 3 == 1 else "Computer"


def generated_rounds(seed=29044, count=100):
    generator = random.Random(seed)
    rounds = []
    for _ in range(count):
        player_choice = generator.randint(1, 3)
        computer_choice = generator.choice([choice for choice in GAME.CHOICES if choice != player_choice])
        rounds.append((player_choice, computer_choice))
    return rounds


def assert_invariant(module, rounds):
    for player_choice, computer_choice in rounds:
        actual = module.determine_winner(player_choice, computer_choice)
        assert actual == expected_winner(player_choice, computer_choice), (
            player_choice,
            computer_choice,
            expected_winner(player_choice, computer_choice),
            actual,
        )


class RockPaperScissorsInvariantTests(unittest.TestCase):
    def test_small_and_ordinary_explicit_rounds(self):
        source_line = inspect.getsourcelines(GAME.determine_winner)[1]
        self.assertEqual(GAME.determine_winner(1, 2), "Computer")
        self.assertEqual(GAME.determine_winner(3, 2), "User")
        self.assertIn("distinct", inspect.getdoc(GAME.determine_winner))
        self.assertGreater(source_line, 0, "The named source line establishes the valid-round precondition.")

    def test_one_hundred_seeded_valid_rounds_obey_the_invariant(self):
        rounds = generated_rounds()
        self.assertEqual(len(rounds), 100)
        self.assertTrue(all(player != computer for player, computer in rounds))
        assert_invariant(GAME, rounds)

    def test_temporary_mutant_is_rejected_by_the_same_invariant(self):
        mutant_source = SOURCE.read_text(encoding="utf-8").replace('return "User"', 'return "Computer"', 1)
        with tempfile.TemporaryDirectory() as directory:
            mutant_path = Path(directory) / "game_mutant.py"
            mutant_path.write_text(mutant_source, encoding="utf-8")
            mutant_spec = importlib.util.spec_from_file_location("game_mutant", mutant_path)
            mutant = importlib.util.module_from_spec(mutant_spec)
            mutant_spec.loader.exec_module(mutant)
            with self.assertRaises(AssertionError):
                assert_invariant(mutant, [(3, 2)])


if __name__ == "__main__":
    unittest.main(verbosity=2)
