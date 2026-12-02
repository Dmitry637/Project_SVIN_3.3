from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from src.cpu import create_machine, dump_memory, run_machine
from src.errors import MachineError

EXIT_SUCCESS = 0
EXIT_ERROR = 1
JSON_INDENT = 2


def build_parser() -> argparse.ArgumentParser:
    """Create the interpreter command-line interface."""
    parser = argparse.ArgumentParser(
        description="Интерпретатор УВМ, вариант 7, этап 3."
    )
    parser.add_argument(
        "--program",
        required=True,
        help="Путь к бинарной программе",
    )
    parser.add_argument("--dump", required=True, help="Путь к JSON-дампу")
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--end", type=int, required=True)
    return parser


def execute(
    program_path: str,
    dump_path: str,
    start: int,
    end: int,
) -> None:
    """Execute a binary program and save an inclusive memory range."""
    program = Path(program_path).read_bytes()
    machine = run_machine(create_machine(program))
    document = dump_memory(machine, start, end)
    Path(dump_path).write_text(
        json.dumps(document, indent=JSON_INDENT),
        encoding="utf-8",
    )
    print(f"Выполнено команд: {machine.executed_instructions}")
    print(f"Дамп памяти сохранён: {dump_path}")


def main(argv: list[str] | None = None) -> int:
    """Run the interpreter and report input or execution errors."""
    args = build_parser().parse_args(argv)
    try:
        execute(
            args.program,
            args.dump,
            args.start,
            args.end,
        )
    except (OSError, MachineError) as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return EXIT_ERROR
    return EXIT_SUCCESS


if __name__ == "__main__":
    raise SystemExit(main())
