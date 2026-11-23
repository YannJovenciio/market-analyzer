import ast
import unittest
from pathlib import Path

from market_analyzer.ingestion import dependencies


class RequireDependencyTests(unittest.TestCase):
    def test_require_pytesseract_returns_the_imported_module(self) -> None:
        import pytesseract

        self.assertIs(dependencies.require_pytesseract(), pytesseract)

    def test_require_imageio_ffmpeg_returns_the_imported_module(self) -> None:
        import imageio_ffmpeg

        self.assertIs(dependencies.require_imageio_ffmpeg(), imageio_ffmpeg)


class TesseractMessageTests(unittest.TestCase):
    def test_names_tesseract_as_a_prerequisite_pip_cannot_install(self) -> None:
        message = dependencies.TESSERACT_NOT_FOUND_MESSAGE
        self.assertIn("Tesseract", message)
        self.assertIn("pip", message)

    def test_points_to_the_readme_prerequisites_section(self) -> None:
        message = dependencies.TESSERACT_NOT_FOUND_MESSAGE
        self.assertIn("Pré-requisitos", message)
        self.assertIn("README.md", message)

    def test_carries_no_url_because_the_readme_owns_it(self) -> None:
        self.assertNotIn("http", dependencies.TESSERACT_NOT_FOUND_MESSAGE)


class ModuleBoundaryTests(unittest.TestCase):
    def test_neither_prints_nor_exits_nor_probes_the_path(self) -> None:
        """The module returns a module or raises; it never acts (design D-2)."""
        source = Path(dependencies.__file__).read_text(encoding="utf-8")
        called = {
            node.func.id if isinstance(node.func, ast.Name) else node.func.attr
            for node in ast.walk(ast.parse(source))
            if isinstance(node, ast.Call)
            and isinstance(node.func, (ast.Name, ast.Attribute))
        }
        forbidden = {"print", "exit", "_exit", "input", "which", "run", "getenv"}
        self.assertEqual(called & forbidden, set())


if __name__ == "__main__":
    unittest.main()
