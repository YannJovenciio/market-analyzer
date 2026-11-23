import argparse
import sys
from collections.abc import Iterable
from pathlib import Path
from typing import TextIO

from market_analyzer.analysis.statistics import summary
from market_analyzer.backtesting.simulator import run
from market_analyzer.ingestion.csv_loader import load_samples


def configure_output_encoding(streams: Iterable[TextIO] | None = None) -> None:
    """Force UTF-8 on the process output streams; no-op when unsupported."""
    if streams is None:
        streams = (sys.stdout, sys.stderr)
    for stream in streams:
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="backslashreplace")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="market-analyzer",
        description="Market analysis and backtesting toolkit.",
    )
    parser.add_argument("--version", action="version", version="0.1.0")
    parser.add_argument("--input", type=Path, required=True, help="Input CSV path.")
    parser.add_argument(
        "--buy-below",
        type=int,
        default=130000,
        help="Simulate a purchase at or below this price.",
    )
    parser.add_argument(
        "--sell-at",
        type=int,
        default=190000,
        help="Simulate a sale at or above this price.",
    )
    parser.add_argument(
        "--fee-rate",
        type=float,
        default=0.0,
        help="Fee per operation as a fraction; e.g. 0.05 for 5%%.",
    )
    return parser


def main() -> None:
    configure_output_encoding()
    args = build_parser().parse_args()
    samples = load_samples(args.input)
    stats = summary(samples)
    trades, open_position = run(
        samples,
        buy_below=args.buy_below,
        sell_at=args.sell_at,
        fee_rate=args.fee_rate,
    )

    print(f"Item: {samples[0].item_id}")
    print(f"Samples: {stats['count']}")
    print(f"Minimum: {stats['minimum']}")
    print(f"Maximum: {stats['maximum']}")
    print(f"Mean: {stats['mean']:.2f}")
    print(f"Median: {stats['median']:.2f}")
    print(f"Simulated trades: {len(trades)}")
    print(f"Simulated profit: {sum(trade.profit for trade in trades):.2f}")
    if open_position is not None:
        print(f"Open position: {open_position.average_price}")


if __name__ == "__main__":
    main()

