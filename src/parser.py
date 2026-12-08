"""Синтаксический разбор с помощью Lark."""

from pathlib import Path

from lark import Lark, UnexpectedInput

GRAMMAR = Path(__file__).with_name("grammar.lark")
PARSER = Lark.open(str(GRAMMAR), parser="lalr")


def parse(source):
    """Строим дерево разбора или сообщаем позицию ошибки."""
    try:
        return PARSER.parse(source)
    except UnexpectedInput as error:
        raise ValueError(
            f"Синтаксическая ошибка: строка {error.line}, "
            f"столбец {error.column}"
        ) from error
