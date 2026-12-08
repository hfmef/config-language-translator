"""Преобразование учебного языка в TOML."""

import tomli_w

from src.evaluator import Evaluator
from src.parser import parse


def translate(source):
    """Разбираем текст, вычисляем значения и формируем TOML."""
    return tomli_w.dumps(Evaluator().document(parse(source)))
