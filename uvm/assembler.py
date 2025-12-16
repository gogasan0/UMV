#!/usr/bin/env python3
"""
Ассемблер для учебной виртуальной машины (УВМ)
"""

import sys
import csv
import struct
from enum import Enum
from typing import List, Tuple, Dict, Any, Optional
import argparse


class CommandType(Enum):
    """Типы команд УВМ"""
    LOAD_CONST = 36  # Загрузка константы
    READ_MEM = 38  # Чтение из памяти
    WRITE_MEM = 61  # Запись в память
    SGN = 29  # Унарная операция sgn()


class Command:
    """Представление команды УВМ"""

    def __init__(self, cmd_type: CommandType, operand: int, line_num: int = 0):
        self.cmd_type = cmd_type
        self.operand = operand  # B поле (константа или адрес)
        self.line_num = line_num

    def __repr__(self) -> str:
        return f"Command(type={self.cmd_type.name}, operand=0x{self.operand:X}, line={self.line_num})"

    def to_binary(self) -> bytes:
        """Преобразование команды в бинарное представление"""
        a = self.cmd_type.value

        if self.cmd_type == CommandType.LOAD_CONST:
            # A=36: биты 0-5, B=константа: биты 6-17 (12 бит)
            if self.operand < 0 or self.operand > 0xFFF:
                raise ValueError(f"Константа {self.operand} выходит за пределы 12 бит")

            # Собираем 24 бита (3 байта)
            # Формат: AAAAAABBBBBBBBBBBB (где A=6 бит, B=12 бит, остальные 6 бит = 0)
            word = (a << 18) | (self.operand << 6)

        elif self.cmd_type == CommandType.READ_MEM or self.cmd_type == CommandType.WRITE_MEM:
            # A=38 или 61: биты 0-5, B=адрес: биты 6-21 (16 бит)
            if self.operand < 0 or self.operand > 0xFFFF:
                raise ValueError(f"Адрес {self.operand} выходит за пределы 16 бит")

            # Формат: AAAAAABBBBBBBBBBBBBBBB (A=6 бит, B=16 бит, остальные 2 бита = 0)
            word = (a << 22) | (self.operand << 6)

        elif self.cmd_type == CommandType.SGN:
            # A=29: биты 0-5, B=смещение: биты 6-17 (12 бит)
            if self.operand < 0 or self.operand > 0xFFF:
                raise ValueError(f"Смещение {self.operand} выходит за пределы 12 бит")

            # Формат: AAAAAABBBBBBBBBBBB (A=6 бит, B=12 бит, остальные 6 бит = 0)
            word = (a << 18) | (self.operand << 6)

        else:
            raise ValueError(f"Неизвестный тип команды: {self.cmd_type}")

        # Преобразуем 24-битное слово в 3 байта (little-endian)
        return word.to_bytes(3, byteorder='little')

    @staticmethod
    def from_binary(data: bytes) -> 'Command':
        """Создание команды из бинарных данных"""
        if len(data) != 3:
            raise ValueError(f"Ожидалось 3 байта, получено {len(data)}")

        word = int.from_bytes(data, byteorder='little')
        a = (word >> 18) & 0x3F  # 6 бит A (биты 18-23)
        b12 = (word >> 6) & 0xFFF  # 12 бит B (биты 6-17)
        b16 = (word >> 6) & 0xFFFF  # 16 бит B (биты 6-21)

        if a == CommandType.LOAD_CONST.value:
            return Command(CommandType.LOAD_CONST, b12)
        elif a == CommandType.READ_MEM.value:
            return Command(CommandType.READ_MEM, b16)
        elif a == CommandType.WRITE_MEM.value:
            return Command(CommandType.WRITE_MEM, b16)
        elif a == CommandType.SGN.value:
            return Command(CommandType.SGN, b12)
        else:
            raise ValueError(f"Неизвестный код команды: {a}")


class Assembler:
    """Ассемблер УВМ"""

    # Маппинг мнемоник на коды команд
    MNEMONICS = {
        'LOAD': CommandType.LOAD_CONST,
        'READ': CommandType.READ_MEM,
        'WRITE': CommandType.WRITE_MEM,
        'SGN': CommandType.SGN,
    }

    def __init__(self):
        self.commands: List[Command] = []
        self.symbol_table: Dict[str, int] = {}

    def parse_csv(self, csv_content: str) -> List[Command]:
        """Парсинг CSV программы"""
        commands = []
        reader = csv.reader(csv_content.strip().splitlines())

        for line_num, row in enumerate(reader, 1):
            if not row or row[0].startswith('#'):
                continue  # Пропускаем пустые строки и комментарии

            if len(row) < 2:
                raise ValueError(f"Строка {line_num}: недостаточно полей")

            mnemonic = row[0].strip().upper()
            if mnemonic not in self.MNEMONICS:
                raise ValueError(f"Строка {line_num}: неизвестная мнемоника '{mnemonic}'")

            # Парсим операнд (может быть десятичным или шестнадцатеричным)
            operand_str = row[1].strip()
            try:
                if operand_str.startswith('0x'):
                    operand = int(operand_str, 16)
                else:
                    operand = int(operand_str)
            except ValueError:
                raise ValueError(f"Строка {line_num}: некорректный операнд '{operand_str}'")

            cmd_type = self.MNEMONICS[mnemonic]
            commands.append(Command(cmd_type, operand, line_num))

        return commands

    def assemble(self, input_file: str, output_file: str, test_mode: bool = False) -> None:
        """Основной метод ассемблирования"""
        try:
            # Чтение исходного файла
            with open(input_file, 'r', encoding='utf-8') as f:
                csv_content = f.read()

            # Парсинг команд
            self.commands = self.parse_csv(csv_content)

            # Вывод промежуточного представления в тестовом режиме
            if test_mode:
                print("=== Промежуточное представление ===")
                for i, cmd in enumerate(self.commands):
                    print(f"{i:3}: {cmd}")
                    # Вывод в формате полей и значений как в спецификации
                    print(f"     A={cmd.cmd_type.value}, B={cmd.operand}")

            # Генерация бинарного кода
            binary_data = bytearray()
            for cmd in self.commands:
                binary_data.extend(cmd.to_binary())

            # Запись в выходной файл
            with open(output_file, 'wb') as f:
                f.write(binary_data)

            # Вывод статистики
            print(f"\nАссемблировано команд: {len(self.commands)}")
            print(f"Размер выходного файла: {len(binary_data)} байт")

            # Вывод байтового представления в тестовом режиме
            if test_mode:
                print("\n=== Байтовое представление ===")
                for i in range(0, len(binary_data), 3):
                    chunk = binary_data[i:i + 3]
                    hex_str = ', '.join(f'0x{b:02X}' for b in chunk)
                    print(f"{i // 3:3}: [{hex_str}]")

                # Проверка соответствия тестовым примерам
                self._verify_test_cases(binary_data)

        except Exception as e:
            print(f"Ошибка ассемблирования: {e}", file=sys.stderr)
            sys.exit(1)

    def _verify_test_cases(self, binary_data: bytes) -> None:
        """Проверка тестовых случаев из спецификации"""
        print("\n=== Проверка тестовых случаев ===")

        # Тест 1: LOAD 700 (A=36, B=700)
        test_cmd = Command(CommandType.LOAD_CONST, 700)
        test_bytes = test_cmd.to_binary()
        expected_bytes = bytes([0x24, 0xAF, 0x00])
        print(f"\nТест LOAD 700:")
        print(f"  Ожидалось: {[f'0x{b:02X}' for b in expected_bytes]}")
        print(f"  Получено:  {[f'0x{b:02X}' for b in test_bytes]}")
        print(f"  Совпадение: {test_bytes == expected_bytes}")

        # Тест 2: READ 159 (A=38, B=159)
        test_cmd = Command(CommandType.READ_MEM, 159)
        test_bytes = test_cmd.to_binary()
        expected_bytes = bytes([0xE6, 0x27, 0x00])
        print(f"\nТест READ 159:")
        print(f"  Ожидалось: {[f'0x{b:02X}' for b in expected_bytes]}")
        print(f"  Получено:  {[f'0x{b:02X}' for b in test_bytes]}")
        print(f"  Совпадение: {test_bytes == expected_bytes}")

        # Тест 3: WRITE 873 (A=61, B=873)
        test_cmd = Command(CommandType.WRITE_MEM, 873)
        test_bytes = test_cmd.to_binary()
        expected_bytes = bytes([0x7D, 0xDA, 0x00])
        print(f"\nТест WRITE 873:")
        print(f"  Ожидалось: {[f'0x{b:02X}' for b in expected_bytes]}")
        print(f"  Получено:  {[f'0x{b:02X}' for b in test_bytes]}")
        print(f"  Совпадение: {test_bytes == expected_bytes}")

        # Тест 4: SGN 756 (A=29, B=756)
        test_cmd = Command(CommandType.SGN, 756)
        test_bytes = test_cmd.to_binary()
        expected_bytes = bytes([0x1D, 0xBD, 0x00])
        print(f"\nТест SGN 756:")
        print(f"  Ожидалось: {[f'0x{b:02X}' for b in expected_bytes]}")
        print(f"  Получено:  {[f'0x{b:02X}' for b in test_bytes]}")
        print(f"  Совпадение: {test_bytes == expected_bytes}")


def main():
    """Точка входа ассемблера"""
    parser = argparse.ArgumentParser(description='Ассемблер учебной виртуальной машины')
    parser.add_argument('input_file', help='Путь к исходному файлу (.csv)')
    parser.add_argument('output_file', help='Путь к выходному бинарному файлу')
    parser.add_argument('--test', action='store_true',
                        help='Режим тестирования с выводом промежуточного представления')

    args = parser.parse_args()

    assembler = Assembler()
    assembler.assemble(args.input_file, args.output_file, args.test)


if __name__ == "__main__":
    main()