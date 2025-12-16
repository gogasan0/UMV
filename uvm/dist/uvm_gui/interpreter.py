#!/usr/bin/env python3
"""
Интерпретатор для учебной виртуальной машины (УВМ)
"""

import sys
import struct
import xml.etree.ElementTree as ET
from typing import List, Optional, Tuple
from assembler import Command, CommandType


class UVMInterpreter:
    """Интерпретатор Учебной Виртуальной Машины"""

    def __init__(self, memory_size: int = 65536):
        # Память данных
        self.data_memory = [0] * memory_size

        # Память команд
        self.code_memory: List[Command] = []

        # Регистры
        self.acc = 0  # Аккумулятор
        self.pc = 0  # Счетчик команд
        self.running = False

        # Статистика
        self.instructions_executed = 0

    def load_program(self, program_file: str) -> None:
        """Загрузка бинарной программы в память команд"""
        try:
            with open(program_file, 'rb') as f:
                binary_data = f.read()

            # Каждая команда занимает 3 байта
            if len(binary_data) % 3 != 0:
                print(f"Предупреждение: размер файла {len(binary_data)} не кратен 3")

            self.code_memory.clear()
            for i in range(0, len(binary_data), 3):
                chunk = binary_data[i:i + 3]
                if len(chunk) == 3:
                    cmd = Command.from_binary(chunk)
                    self.code_memory.append(cmd)

            print(f"Загружено команд: {len(self.code_memory)}")

        except Exception as e:
            print(f"Ошибка загрузки программы: {e}", file=sys.stderr)
            sys.exit(1)

    def execute_command(self, cmd: Command) -> None:
        """Выполнение одной команды"""
        try:
            if cmd.cmd_type == CommandType.LOAD_CONST:
                # Загрузка константы в аккумулятор
                self.acc = cmd.operand

            elif cmd.cmd_type == CommandType.READ_MEM:
                # Чтение из памяти в аккумулятор
                if 0 <= cmd.operand < len(self.data_memory):
                    self.acc = self.data_memory[cmd.operand]
                else:
                    raise IndexError(f"Адрес памяти {cmd.operand} вне диапазона")

            elif cmd.cmd_type == CommandType.WRITE_MEM:
                # Запись аккумулятора в память
                if 0 <= cmd.operand < len(self.data_memory):
                    self.data_memory[cmd.operand] = self.acc
                else:
                    raise IndexError(f"Адрес памяти {cmd.operand} вне диапазона")

            elif cmd.cmd_type == CommandType.SGN:
                # Унарная операция sgn()
                # Адрес = аккумулятор + смещение
                address = self.acc + cmd.operand
                if 0 <= address < len(self.data_memory):
                    value = self.data_memory[address]
                    # Функция знака: -1 если < 0, 0 если = 0, 1 если > 0
                    if value < 0:
                        self.acc = -1
                    elif value > 0:
                        self.acc = 1
                    else:
                        self.acc = 0
                else:
                    raise IndexError(f"Адрес памяти {address} вне диапазона")

            else:
                raise ValueError(f"Неизвестный тип команды: {cmd.cmd_type}")

            self.instructions_executed += 1

        except Exception as e:
            print(f"Ошибка выполнения команды: {e}", file=sys.stderr)
            self.running = False

    def run(self) -> None:
        """Основной цикл выполнения программы"""
        if not self.code_memory:
            print("Ошибка: программа не загружена")
            return

        print("Запуск интерпретатора УВМ...")
        self.running = True
        self.pc = 0
        self.instructions_executed = 0

        while self.running and self.pc < len(self.code_memory):
            cmd = self.code_memory[self.pc]
            self.execute_command(cmd)
            self.pc += 1

        print(f"\nВыполнение завершено.")
        print(f"Всего выполнено команд: {self.instructions_executed}")
        print(f"Значение аккумулятора: {self.acc}")

    def dump_memory(self, dump_file: str, start_addr: int = 0, end_addr: int = 100) -> None:
        """Создание дампа памяти в формате XML"""
        if end_addr > len(self.data_memory):
            end_addr = len(self.data_memory)
        if start_addr < 0:
            start_addr = 0

        try:
            # Создаем XML структуру
            root = ET.Element("memory_dump")
            root.set("start_address", hex(start_addr))
            root.set("end_address", hex(end_addr))
            root.set("total_memory", str(len(self.data_memory)))

            for addr in range(start_addr, end_addr):
                memory_elem = ET.SubElement(root, "memory_cell")
                memory_elem.set("address", hex(addr))
                memory_elem.set("value", str(self.data_memory[addr]))
                memory_elem.set("value_hex", hex(self.data_memory[addr] & 0xFFFFFFFF))

            # Форматируем и записываем XML
            tree = ET.ElementTree(root)
            ET.indent(tree, space="  ", level=0)
            tree.write(dump_file, encoding="utf-8", xml_declaration=True)

            print(f"\nДамп памяти сохранен в: {dump_file}")
            print(f"Диапазон адресов: {start_addr} (0x{start_addr:X}) - {end_addr} (0x{end_addr:X})")

        except Exception as e:
            print(f"Ошибка создания дампа памяти: {e}", file=sys.stderr)

    def initialize_memory(self, address: int, values: List[int]) -> None:
        """Инициализация памяти начальными значениями"""
        for i, value in enumerate(values):
            if 0 <= address + i < len(self.data_memory):
                self.data_memory[address + i] = value

    def print_memory_range(self, start_addr: int = 0, count: int = 20) -> None:
        """Вывод диапазона памяти на экран"""
        print(f"\nДамп памяти [{start_addr} - {start_addr + count - 1}]:")
        print("-" * 40)
        print("Адрес   | Значение | Шестнадцатеричное")
        print("-" * 40)

        for i in range(count):
            addr = start_addr + i
            if addr < len(self.data_memory):
                value = self.data_memory[addr]
                print(f"{addr:7} | {value:8} | 0x{value:08X}")