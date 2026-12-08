"""Командный интерфейс транслятора."""

import argparse
import sys
from pathlib import Path

from src.translator import translate


def main():
    """Читаем входной файл и записываем результат."""
    parser = argparse.ArgumentParser(description="Config translator")
    parser.add_argument("-i", "--input", required=True, type=Path)
    parser.add_argument("-o", "--output", required=True, type=Path)
    args = parser.parse_args()
    try:
        result = translate(args.input.read_text(encoding="utf-8"))
        args.output.write_text(result, encoding="utf-8")
    except (ValueError, OSError, OverflowError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
