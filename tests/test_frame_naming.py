import unittest
from pathlib import Path

from market_analyzer.ingestion.frame_naming import (
    FRAME_GLOB,
    frame_name,
    frame_seconds,
    sort_frames,
)


class FrameNamingTests(unittest.TestCase):
    def test_round_trip_preserves_timestamp(self) -> None:
        for seconds in (0, 10, 9999.9, 10000.0):
            with self.subTest(seconds=seconds):
                name = frame_name(seconds)
                self.assertEqual(frame_seconds(Path(name)), float(f"{seconds:.1f}"))

    def test_builds_the_exact_contract_name(self) -> None:
        self.assertEqual(frame_name(10.0), "frame_0010.0s.png")

    def test_built_name_matches_the_shared_glob(self) -> None:
        for seconds in (0, 10, 9999.9, 10000.0):
            with self.subTest(seconds=seconds):
                self.assertTrue(Path(frame_name(seconds)).match(FRAME_GLOB))

    def test_rejects_name_outside_the_contract(self) -> None:
        invalid_names = (
            "frame_10.0s.png",
            "frame_0010.00s.png",
            "frame_0010s.png",
            "frame_abcd.0s.png",
            "0010.0s.png",
            "frame_0010.0s.PNG",
            "frame_0010.0s.png\n",
        )
        for name in invalid_names:
            with self.subTest(name=name):
                with self.assertRaises(ValueError) as raised:
                    frame_seconds(Path(name))
                self.assertIn(name, str(raised.exception))

    def test_rejects_negative_seconds(self) -> None:
        with self.assertRaises(ValueError) as raised:
            frame_name(-1.0)
        self.assertIn("-1.0", str(raised.exception))

    def test_rejects_non_finite_seconds(self) -> None:
        for seconds in (float("inf"), float("-inf"), float("nan")):
            with self.subTest(seconds=seconds):
                with self.assertRaises(ValueError):
                    frame_name(seconds)

    def test_sorts_frames_numerically_not_lexicographically(self) -> None:
        paths = [Path("frame_10000.0s.png"), Path("frame_9999.9s.png")]
        ordered = sort_frames(paths)
        self.assertEqual(
            [path.name for path in ordered],
            ["frame_9999.9s.png", "frame_10000.0s.png"],
        )
        # Guards the very case the padding stops covering past 9999.9s.
        self.assertNotEqual(ordered, sorted(paths))

    def test_sort_frames_propagates_an_intruding_name(self) -> None:
        paths = [Path("frame_0010.0s.png"), Path("thumbnail.png")]
        with self.assertRaises(ValueError) as raised:
            sort_frames(paths)
        self.assertIn("thumbnail.png", str(raised.exception))


if __name__ == "__main__":
    unittest.main()
