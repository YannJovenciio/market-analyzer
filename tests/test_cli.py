import unittest

from market_analyzer.cli import configure_output_encoding


class ConfigureOutputEncodingTests(unittest.TestCase):
    def test_stream_without_reconfigure_does_not_raise(self) -> None:
        configure_output_encoding(streams=[object()])


if __name__ == "__main__":
    unittest.main()
