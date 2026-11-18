"""Single definition of the sampled-frame filename contract."""

import re
from collections.abc import Iterable
from pathlib import Path
from typing import Final

FRAME_GLOB: Final[str] = "frame_*.png"

_FRAME_NAME: Final[re.Pattern[str]] = re.compile(r"^frame_(\d{4,}\.\d)s\.png$")

_INFINITY: Final[float] = float("inf")


def frame_name(seconds: float) -> str:
    """Build the canonical sampled-frame filename for a timestamp."""
    # The chained comparison also rejects NaN, since every NaN comparison is
    # false, so finiteness needs no extra import.
    if not 0.0 <= seconds < _INFINITY:
        raise ValueError(
            f"Frame timestamp must be finite and non-negative: {seconds!r}"
        )
    return f"frame_{seconds:06.1f}s.png"


def frame_seconds(path: Path) -> float:
    """Recover the timestamp encoded in a sampled-frame filename."""
    match = _FRAME_NAME.fullmatch(path.name)
    if match is None:
        raise ValueError(f"Invalid sampled frame name: {path.name}")
    return float(match.group(1))


def sort_frames(paths: Iterable[Path]) -> list[Path]:
    """Order sampled frames by their numeric timestamp, never lexicographically."""
    return sorted(paths, key=frame_seconds)
