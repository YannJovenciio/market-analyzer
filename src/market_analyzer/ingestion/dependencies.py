"""Late imports of the external dependencies used by the ingestion modules."""

from types import ModuleType
from typing import Final

TESSERACT_NOT_FOUND_MESSAGE: Final[str] = (
    "Tesseract OCR executable was not found. It is an external prerequisite, "
    "not installable with pip: see 'Pré-requisitos' in README.md."
)


def require_pytesseract() -> ModuleType:
    """Import pytesseract, turning absence into an actionable error."""
    try:
        import pytesseract
    except ImportError as error:
        raise RuntimeError(
            "pytesseract is not installed. Run: python -m pip install -e ."
        ) from error
    return pytesseract


def require_imageio_ffmpeg() -> ModuleType:
    """Import imageio_ffmpeg, turning absence into an actionable error."""
    try:
        import imageio_ffmpeg
    except ImportError as error:
        raise RuntimeError(
            "imageio-ffmpeg is not installed. Run: python -m pip install -e ."
        ) from error
    return imageio_ffmpeg
