"""Independent reference table for normalized pose landmark coordinates."""

from dataclasses import dataclass
import importlib.util
import inspect
from pathlib import Path
import unittest


SOURCE = Path(__file__).parents[1] / "Pose_Estimation_Using_OpenCV" / "PoseEstimation.py"
SPEC = importlib.util.spec_from_file_location("pose_estimation", SOURCE)
POSE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(POSE)


@dataclass(frozen=True)
class Landmark:
    x: float
    y: float


# The expected pixels are a reviewed, fixed table rather than a call to the
# function under test. It covers the zero boundary and ordinary coordinates.
CASES = [
    ((0.0, 0.0), (1, 1, 3), (0, 0)),
    ((0.5, 0.25), (100, 200, 3), (100, 25)),
    ((0.1, 0.1), (10, 10, 3), (1, 1)),
    ((0.9, 0.9), (10, 10, 3), (9, 9)),
    ((0.33, 0.66), (30, 60, 3), (19, 19)),
    ((0.25, 0.75), (8, 12, 3), (3, 6)),
    ((0.8, 0.2), (5, 15, 3), (12, 1)),
    ((0.01, 0.99), (100, 100, 3), (1, 99)),
    ((0.99, 0.01), (100, 100, 3), (99, 1)),
    ((0.4, 0.6), (25, 50, 3), (20, 15)),
    ((0.125, 0.875), (16, 32, 3), (4, 14)),
    ((0.5, 0.5), (3, 3, 3), (1, 1)),
    ((0.2, 0.8), (50, 5, 3), (1, 40)),
    ((0.6, 0.4), (5, 50, 3), (30, 2)),
    ((0.7, 0.3), (7, 9, 3), (6, 2)),
    ((0.3, 0.7), (9, 7, 3), (2, 6)),
    ((0.45, 0.55), (20, 40, 3), (18, 11)),
    ((0.55, 0.45), (40, 20, 3), (11, 18)),
    ((0.125, 0.25), (24, 40, 3), (5, 6)),
    ((0.875, 0.75), (24, 40, 3), (35, 18)),
]


class LandmarkReferenceTests(unittest.TestCase):
    def test_fixed_reference_table(self):
        source_line = inspect.getsourcelines(POSE.landmark_to_pixel)[1]
        for (x, y), image_shape, expected in CASES:
            with self.subTest(x=x, y=y, image_shape=image_shape):
                self.assertEqual(
                    POSE.landmark_to_pixel(Landmark(x, y), image_shape),
                    expected,
                    f"Source line {source_line} establishes the normalized-coordinate precondition.",
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
