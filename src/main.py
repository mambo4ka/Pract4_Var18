
import argparse
import sys
from pathlib import Path

from src.converter import to_toml
from src.parser import ConfigError, ConfigParser


def build_argument_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Преобразование учебного языка варианта 18 в TOML."
    )
    parser.add_argument("input", help="путь к входному файлу")
    return parser


def read_source(path: str) -> str:
    return Path(path).read_text(encoding="utf-8")


def convert_file(path: str) -> str:
    source = read_source(path)
    configuration = ConfigParser().parse(source)
    return to_toml(configuration)


def main(argv: list[str] | None = None) -> int:
    arguments = build_argument_parser().parse_args(argv)
    try:
        result = convert_file(arguments.input)
    except (OSError, UnicodeError, ConfigError) as error:
        print(f"Ошибка: {error}", file=sys.stderr)
        return 1
    sys.stdout.write(result)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
