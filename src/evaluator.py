"""Вычисление констант и постфиксных выражений."""

import operator

from lark import Tree

ARITHMETIC = {"+": operator.add, "-": operator.sub, "*": operator.mul}
OPERAND_COUNT = 2


def apply_operation(symbol, left, right):
    """Выполняем бинарную операцию с проверкой типов."""
    if symbol in ("concat", "concat()"):
        if isinstance(left, str) and isinstance(right, str):
            return left + right
        raise ValueError("concat требует две строки")
    if not isinstance(left, int) or not isinstance(right, int):
        raise ValueError("Арифметика требует два числа")
    return ARITHMETIC[symbol](left, right)


class Evaluator:
    """Храним константы и вычисляем узлы дерева."""

    def __init__(self):
        """Создаём таблицу констант."""
        self.constants = {}

    def binary(self, children):
        """Преобразуем двоичное число."""
        return int(str(children[0]), 2)

    def decimal(self, children):
        """Читаем десятичное число внутри выражения."""
        return int(str(children[0]))

    def string(self, children):
        """Удаляем ограничители строки."""
        return str(children[0])[2:-1]

    def array(self, children):
        """Рекурсивно вычисляем элементы массива."""
        return [self.evaluate(child) for child in children]

    def reference(self, children):
        """Получаем ранее объявленную константу."""
        name = str(children[0])
        if name not in self.constants:
            raise ValueError(f"Неизвестная константа: {name}")
        return self.constants[name]

    def expression(self, children):
        """Вычисляем постфиксное выражение через стек."""
        stack = []
        for child in children:
            if child.data == "operation":
                self.reduce_stack(stack, str(child.children[0]))
            else:
                stack.append(self.evaluate(child))
        if len(stack) != 1:
            raise ValueError("Выражение должно давать одно значение")
        return stack[0]

    def reduce_stack(self, stack, symbol):
        """Извлекаем правый и левый операнды."""
        if len(stack) < OPERAND_COUNT:
            raise ValueError(f"Недостаточно операндов: {symbol}")
        right = stack.pop()
        left = stack.pop()
        stack.append(apply_operation(symbol, left, right))

    def assignment(self, children):
        """Объявляем константу без повторного определения."""
        name = str(children[0])
        if name in self.constants:
            raise ValueError(f"Повторное объявление: {name}")
        self.constants[name] = self.evaluate(children[1])

    def evaluate(self, node):
        """Выбираем обработчик по типу узла."""
        if not isinstance(node, Tree):
            raise ValueError("Неизвестный узел")
        return getattr(self, str(node.data))(node.children)

    def document(self, tree):
        """Формируем таблицу TOML из объявлений и итогового значения."""
        result = {}
        for node in tree.children:
            if node.data == "assignment":
                self.evaluate(node)
            else:
                result["value"] = self.evaluate(node)
        return {**self.constants, **result}
