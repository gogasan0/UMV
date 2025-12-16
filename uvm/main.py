#!/usr/bin/env python3
"""
Основной скрипт для управления УВМ
"""

import sys
import os
from assembler import Assembler, Command, CommandType
from interpreter import UVMInterpreter


def run_assembler():
    """Запуск ассемблера"""
    if len(sys.argv) < 3:
        print("Использование: python main.py assemble <input.csv> <output.bin> [--test]")
        return

    input_file = sys.argv[2]
    output_file = sys.argv[3]
    test_mode = '--test' in sys.argv

    assembler = Assembler()
    assembler.assemble(input_file, output_file, test_mode)


def run_interpreter():
    """Запуск интерпретатора"""
    if len(sys.argv) < 4:
        print("Использование: python main.py interpret <program.bin> <memory_dump.xml> [start_addr end_addr]")
        return

    program_file = sys.argv[2]
    dump_file = sys.argv[3]
    start_addr = int(sys.argv[4]) if len(sys.argv) > 4 else 0
    end_addr = int(sys.argv[5]) if len(sys.argv) > 5 else 100

    interpreter = UVMInterpreter()
    interpreter.load_program(program_file)
    interpreter.run()
    interpreter.dump_memory(dump_file, start_addr, end_addr)


def run_tests():
    """Запуск тестов"""
    print("Запуск тестовых программ...")

    test_dir = "test_programs"
    assembler = Assembler()

    # Тест всех команд из спецификации
    print("\n1. Тестирование всех команд из спецификации:")
    assembler.assemble(
        os.path.join(test_dir, "all_tests.csv"),
        "all_tests.bin",
        test_mode=True
    )

    # Индивидуальные тесты
    tests = [
        ("test_const.csv", "LOAD 700"),
        ("test_memory.csv", "READ 159"),
        ("test_write.csv", "WRITE 873"),
        ("test_sgn.csv", "SGN 756"),
    ]

    print("\n2. Индивидуальные тесты:")
    for test_file, description in tests:
        print(f"\n{description}:")
        assembler.assemble(
            os.path.join(test_dir, test_file),
            f"{test_file.replace('.csv', '.bin')}",
            test_mode=False
        )


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Использование: python main.py <command>")
        print("Команды:")
        print("  assemble  - ассемблирование программы")
        print("  interpret - выполнение программы")
        print("  test      - запуск тестов")
        sys.exit(1)

    command = sys.argv[1].lower()

    if command == "assemble":
        run_assembler()
    elif command == "interpret":
        run_interpreter()
    elif command == "test":
        run_tests()
    else:
        print(f"Неизвестная команда: {command}")
        sys.exit(1)