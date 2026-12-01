"""Ассемблер УВМ для практической работы № 3, вариант 13, этап 1."""

import argparse
import json
from pathlib import Path


FIELD_NAMES = ("A", "B", "C", "D")
REGISTER_BITS = 4
VALUE_BITS = 12
ADDRESS_BITS = 31
MIN_OPERAND = 0

COMMANDS = {
    "LOAD_CONST": (100, (("register", REGISTER_BITS), ("value", VALUE_BITS))),
    "READ_MEM": (
        57,
        (
            ("address_register", REGISTER_BITS),
            ("target_register", REGISTER_BITS),
        ),
    ),
    "WRITE_MEM": (
        17,
        (("source_register", REGISTER_BITS), ("address", ADDRESS_BITS)),
    ),
    "SUB": (
        93,
        (
            ("source_register", REGISTER_BITS),
            ("offset", VALUE_BITS),
            ("base_register", REGISTER_BITS),
        ),
    ),
}


def read_operand(command, name, bits):
    """Вернуть целочисленный операнд, проверив ширину поля."""
    value = command[name]
    limit = 1 << bits
    if type(value) is not int or not MIN_OPERAND <= value < limit:
        raise ValueError(f"{name}: ожидается целое число от 0 до {limit - 1}")
    return value


def translate_command(command):
    """Перевести одну JSON-команду в словарь полей УВМ."""
    if not isinstance(command, dict):
        raise ValueError("ожидается объект JSON")

    operation = command.get("op")
    if not isinstance(operation, str) or operation not in COMMANDS:
        raise ValueError(f"неизвестная команда {operation!r}")

    opcode, operands = COMMANDS[operation]
    expected_names = {name for name, _ in operands}
    if command.keys() - {"op"} != expected_names:
        names = ", ".join(name for name, _ in operands)
        raise ValueError(f"{operation}: ожидаются операнды {names}")

    values = [opcode]
    values.extend(read_operand(command, name, bits) for name, bits in operands)
    return dict(zip(FIELD_NAMES, values))


def assemble(program):
    """Сохранить порядок команд и указать номер при ошибке разбора."""
    if not isinstance(program, list):
        raise ValueError("программа должна быть массивом JSON")

    instructions = []
    for number, command in enumerate(program, start=1):
        try:
            instructions.append(translate_command(command))
        except ValueError as error:
            raise ValueError(f"команда {number}: {error}") from error
    return instructions


def main():
    """Разобрать аргументы CLI, прочитать JSON и обработать режим теста."""
    parser = argparse.ArgumentParser(description="Ассемблер УВМ. Этап 1.")
    parser.add_argument("source", type=Path, help="путь к программе JSON")
    parser.add_argument("output", type=Path, help="путь к двоичному файлу")
    parser.add_argument("--test", action="store_true", help="вывести поля УВМ")
    args = parser.parse_args()

    try:
        program = json.loads(args.source.read_text(encoding="utf-8-sig"))
        instructions = assemble(program)
    except (OSError, ValueError) as error:
        parser.exit(1, f"Ошибка: {error}\n")

    if args.test:
        for instruction in instructions:
            fields = (f"{key}={value}" for key, value in instruction.items())
            print(", ".join(fields))


if __name__ == "__main__":
    main()
