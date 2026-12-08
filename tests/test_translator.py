"""Проверки всех конструкций варианта 7."""

import subprocess
import sys
import tempfile
import tomllib
import unittest
from pathlib import Path

from src.translator import translate


class TranslatorTests(unittest.TestCase):
    """Проверяем синтаксис, вычисления и вывод."""

    def check(self, source, expected):
        """Сравниваем разобранный TOML с ожидаемыми данными."""
        self.assertEqual(tomllib.loads(translate(source)), expected)

    def test_literals(self):
        """Двоичные числа, строки и допустимые имена."""
        self.check('A = 0b101; _x2 = 0B0; Text = @"Привет";',
                   {"A": 5, "_x2": 0, "Text": "Привет"})

    def test_arrays(self):
        """Пустые, смешанные и вложенные массивы."""
        self.check('[0b1 @"x" [] [0B10]]',
                   {"value": [1, "x", [], [2]]})

    def test_arithmetic(self):
        """Все арифметические операции и порядок операндов."""
        self.check("A = 0b101; B = !(A 1 + 0b10 * 0b11 -);",
                   {"A": 5, "B": 9})

    def test_concat(self):
        """Конкатенация строк и ссылки на константы."""
        self.check('A = @"a"; B = !(A @"b" concat());',
                   {"A": "a", "B": "ab"})

    def test_nested_expression(self):
        """Выражения внутри массива и других выражений."""
        self.check("[!(0b1 !(0b10 1 +) *)]", {"value": [3]})

    def test_errors(self):
        """Некорректный синтаксис и семантика."""
        cases = (
            "A = 0b102;", "a = 0b1;", "A = 1;",
            'A = @"x;', "[0b1, 0b0]", "A = 0b1",
            "!(MISSING 1 +)", "!(1 +)", "!(1 2)",
            '!(@"a" 1 +)', "!(1 2 concat())",
            "A = 0b1; A = 0b0;",
        )
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaises(ValueError):
                    translate(source)

    def test_examples(self):
        """Проверяем две предметные области."""
        folder = Path(__file__).resolve().parents[1] / "examples"
        server = tomllib.loads(translate(
            (folder / "server.cfg").read_text(encoding="utf-8")))
        shop = tomllib.loads(translate(
            (folder / "shop.cfg").read_text(encoding="utf-8")))
        self.assertEqual(server["MAX_WORKERS"], 5)
        self.assertEqual(server["ENDPOINT"], "localhost:8080")
        self.assertEqual(shop["DISCOUNTED"], 28)

    def test_cli(self):
        """Проверяем чтение и запись файлов через CLI."""
        with tempfile.TemporaryDirectory() as folder:
            source = Path(folder) / "in.cfg"
            output = Path(folder) / "out.toml"
            source.write_text("A = 0b1;", encoding="utf-8")
            command = [sys.executable, "run.py", "-i", str(source),
                       "-o", str(output)]
            subprocess.run(command, check=True)
            self.assertEqual(tomllib.loads(output.read_text()), {"A": 1})
            source.write_text("A = ;", encoding="utf-8")
            result = subprocess.run(command, capture_output=True)
            self.assertEqual(result.returncode, 1)


if __name__ == "__main__":
    unittest.main()
