from __future__ import annotations

import argparse
from pathlib import Path


def main() -> int:
    """Convert the checked-in hexadecimal fixture to a binary file."""
    parser = argparse.ArgumentParser()
    parser.add_argument("source", help="Hexadecimal text file")
    parser.add_argument("output", help="Binary output file")
    args = parser.parse_args()
    text = Path(args.source).read_text(encoding="utf-8")
    Path(args.output).write_bytes(bytes.fromhex(text))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
