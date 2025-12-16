#!/usr/bin/env python3
"""
GUI приложение для Учебной Виртуальной Машины
"""

import sys
import os
from pathlib import Path
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QHBoxLayout, QTextEdit, QPushButton, QLabel,
                             QSplitter, QFileDialog, QMessageBox, QSpinBox,
                             QTableWidget, QTableWidgetItem, QHeaderView,
                             QTabWidget, QGroupBox, QFormLayout, QCheckBox)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont, QSyntaxHighlighter, QTextCharFormat, QColor

from assembler import Assembler
from interpreter import UVMInterpreter


class UVMHighlighter(QSyntaxHighlighter):
    """Синтаксический подсветчик для языка ассемблера УВМ"""

    def __init__(self, document):
        super().__init__(document)

        self.highlighting_rules = []

        # Ключевые слова (команды)
        keyword_format = QTextCharFormat()
        keyword_format.setForeground(QColor("#0000FF"))
        keyword_format.setFontWeight(QFont.Bold)

        keywords = ["LOAD", "READ", "WRITE", "SGN"]
        for word in keywords:
            pattern = fr"\b{word}\b"
            self.highlighting_rules.append((pattern, keyword_format))

        # Комментарии
        comment_format = QTextCharFormat()
        comment_format.setForeground(QColor("#008000"))

        self.highlighting_rules.append((r"#.*", comment_format))

        # Числа (десятичные и шестнадцатеричные)
        number_format = QTextCharFormat()
        number_format.setForeground(QColor("#FF0000"))

        self.highlighting_rules.append((r"\b\d+\b", number_format))
        self.highlighting_rules.append((r"\b0x[0-9A-Fa-f]+\b", number_format))

    def highlightBlock(self, text):
        for pattern, format in self.highlighting_rules:
            import re
            for match in re.finditer(pattern, text):
                self.setFormat(match.start(), match.end() - match.start(), format)


class ExecutionThread(QThread):
    """Поток для выполнения программы УВМ"""

    execution_finished = pyqtSignal(str)
    memory_updated = pyqtSignal()

    def __init__(self, assembler, interpreter, source_code):
        super().__init__()
        self.assembler = assembler
        self.interpreter = interpreter
        self.source_code = source_code
        self.temp_file = "temp_program.bin"
        self.dump_file = "memory_dump.xml"

    def run(self):
        try:
            # Ассемблирование
            with open("temp_source.csv", "w", encoding="utf-8") as f:
                f.write(self.source_code)

            self.assembler.assemble("temp_source.csv", self.temp_file, test_mode=False)

            # Выполнение
            self.interpreter.load_program(self.temp_file)
            self.interpreter.run()

            # Создание дампа
            self.interpreter.dump_memory(self.dump_file, 0, 100)

            # Сигнал об обновлении памяти
            self.memory_updated.emit()

            self.execution_finished.emit("Выполнение успешно завершено!")

        except Exception as e:
            self.execution_finished.emit(f"Ошибка: {str(e)}")

        finally:
            # Удаление временных файлов
            if os.path.exists("temp_source.csv"):
                os.remove("temp_source.csv")
            if os.path.exists(self.temp_file):
                os.remove(self.temp_file)


class UVMGUI(QMainWindow):
    """Главное окно GUI приложения УВМ"""

    def __init__(self):
        super().__init__()
        self.assembler = Assembler()
        self.interpreter = UVMInterpreter()
        self.init_ui()

        # Инициализация памяти тестовыми данными
        self.init_test_data()

    def init_test_data(self):
        """Инициализация тестовыми данными"""
        # Вектор для sgn() теста: смешанные положительные, отрицательные и нулевые значения
        test_vector = [5, -3, 0, 10, -7, 2, -1, 0, 8, -4]
        for i, value in enumerate(test_vector):
            self.interpreter.data_memory[1000 + i] = value

        # Дополнительные тестовые данные
        self.interpreter.data_memory[5000] = -10
        self.interpreter.data_memory[5001] = 20
        self.interpreter.data_memory[3000] = 15

    def init_ui(self):
        """Инициализация пользовательского интерфейса"""
        self.setWindowTitle("Учебная Виртуальная Машина (УВМ)")
        self.setGeometry(100, 100, 1200, 800)

        # Центральный виджет
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Основной layout
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)

        # Панель кнопок управления
        control_panel = self.create_control_panel()
        main_layout.addWidget(control_panel)

        # Splitter для редактора и вывода
        splitter = QSplitter(Qt.Horizontal)

        # Левая панель: редактор кода и память команд
        left_panel = QTabWidget()

        # Вкладка редактора кода
        code_tab = QWidget()
        code_layout = QVBoxLayout()
        code_tab.setLayout(code_layout)

        self.code_editor = QTextEdit()
        self.code_editor.setFont(QFont("Courier New", 10))
        self.code_editor.setPlainText(self.get_default_program())

        # Подсветка синтаксиса
        highlighter = UVMHighlighter(self.code_editor.document())

        code_layout.addWidget(QLabel("Редактор программы (CSV формат):"))
        code_layout.addWidget(self.code_editor)

        left_panel.addTab(code_tab, "Исходный код")

        # Вкладка памяти команд
        code_memory_tab = QWidget()
        code_memory_layout = QVBoxLayout()
        code_memory_tab.setLayout(code_memory_layout)

        self.code_memory_table = QTableWidget()
        self.code_memory_table.setColumnCount(4)
        self.code_memory_table.setHorizontalHeaderLabels(["Адрес", "Код", "Мнемоника", "Операнд"])
        self.code_memory_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        code_memory_layout.addWidget(QLabel("Память команд:"))
        code_memory_layout.addWidget(self.code_memory_table)

        left_panel.addTab(code_memory_tab, "Память команд")

        # Правая панель: дамп памяти и информация
        right_panel = QTabWidget()

        # Вкладка дампа памяти
        memory_tab = QWidget()
        memory_layout = QVBoxLayout()
        memory_tab.setLayout(memory_layout)

        # Настройки дампа
        dump_settings = QGroupBox("Настройки отображения памяти")
        dump_settings_layout = QFormLayout()

        self.start_addr_spin = QSpinBox()
        self.start_addr_spin.setRange(0, 65535)
        self.start_addr_spin.setValue(0)

        self.end_addr_spin = QSpinBox()
        self.end_addr_spin.setRange(1, 65535)
        self.end_addr_spin.setValue(100)

        dump_settings_layout.addRow("Начальный адрес:", self.start_addr_spin)
        dump_settings_layout.addRow("Конечный адрес:", self.end_addr_spin)
        dump_settings.setLayout(dump_settings_layout)

        memory_layout.addWidget(dump_settings)

        self.memory_table = QTableWidget()
        self.memory_table.setColumnCount(3)
        self.memory_table.setHorizontalHeaderLabels(["Адрес", "Значение", "Шестнадцатеричное"])
        self.memory_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        memory_layout.addWidget(QLabel("Дамп памяти данных:"))
        memory_layout.addWidget(self.memory_table)

        right_panel.addTab(memory_tab, "Память данных")

        # Вкладка информации о состоянии
        status_tab = QWidget()
        status_layout = QVBoxLayout()
        status_tab.setLayout(status_layout)

        self.status_display = QTextEdit()
        self.status_display.setReadOnly(True)
        self.status_display.setMaximumHeight(200)

        self.registers_display = QTextEdit()
        self.registers_display.setReadOnly(True)
        self.registers_display.setMaximumHeight(150)

        status_layout.addWidget(QLabel("Статус выполнения:"))
        status_layout.addWidget(self.status_display)
        status_layout.addWidget(QLabel("Регистры:"))
        status_layout.addWidget(self.registers_display)

        right_panel.addTab(status_tab, "Состояние")

        # Добавляем панели в splitter
        splitter.addWidget(left_panel)
        splitter.addWidget(right_panel)
        splitter.setSizes([600, 600])

        main_layout.addWidget(splitter)

        # Обновление отображения памяти
        self.update_memory_display()
        self.update_registers_display()

    def create_control_panel(self):
        """Создание панели управления"""
        panel = QWidget()
        layout = QHBoxLayout()
        panel.setLayout(layout)

        # Кнопки управления
        self.assemble_btn = QPushButton("Ассемблировать")
        self.assemble_btn.clicked.connect(self.assemble_program)

        self.run_btn = QPushButton("Выполнить")
        self.run_btn.clicked.connect(self.run_program)

        self.load_btn = QPushButton("Загрузить программу")
        self.load_btn.clicked.connect(self.load_program)

        self.save_btn = QPushButton("Сохранить программу")
        self.save_btn.clicked.connect(self.save_program)

        self.save_memory_btn = QPushButton("Сохранить дамп памяти")
        self.save_memory_btn.clicked.connect(self.save_memory_dump)

        self.example_btn = QPushButton("Загрузить пример")
        self.example_btn.clicked.connect(self.load_example)

        layout.addWidget(self.assemble_btn)
        layout.addWidget(self.run_btn)
        layout.addWidget(self.load_btn)
        layout.addWidget(self.save_btn)
        layout.addWidget(self.save_memory_btn)
        layout.addWidget(self.example_btn)

        return panel

    def get_default_program(self):
        """Возвращает программу по умолчанию"""
        return """# Пример программы для УВМ
# Вычисление sgn() для вектора из 10 элементов

# Инициализация памяти тестовыми данными
# (в интерпретаторе уже инициализировано)

# Элемент 0
LOAD, 1000
SGN, 0
WRITE, 1000

# Элемент 1
LOAD, 1001
SGN, 0
WRITE, 1001

# Элемент 2
LOAD, 1002
SGN, 0
WRITE, 1002

# Элемент 3
LOAD, 1003
SGN, 0
WRITE, 1003

# Элемент 4
LOAD, 1004
SGN, 0
WRITE, 1004

# Элемент 5
LOAD, 1005
SGN, 0
WRITE, 1005

# Элемент 6
LOAD, 1006
SGN, 0
WRITE, 1006

# Элемент 7
LOAD, 1007
SGN, 0
WRITE, 1007

# Элемент 8
LOAD, 1008
SGN, 0
WRITE, 1008

# Элемент 9
LOAD, 1009
SGN, 0
WRITE, 1009
"""

    def assemble_program(self):
        """Ассемблирование программы"""
        try:
            source_code = self.code_editor.toPlainText()
            with open("temp_asm.csv", "w", encoding="utf-8") as f:
                f.write(source_code)

            self.assembler.assemble("temp_asm.csv", "temp_program.bin", test_mode=False)

            # Загрузка и отображение памяти команд
            self.interpreter.load_program("temp_program.bin")
            self.display_code_memory()

            self.status_display.append("Программа успешно ассемблирована.")

            # Удаление временного файла
            if os.path.exists("temp_asm.csv"):
                os.remove("temp_asm.csv")

        except Exception as e:
            QMessageBox.critical(self, "Ошибка ассемблирования", str(e))

    def run_program(self):
        """Запуск выполнения программы"""
        # Блокировка кнопок во время выполнения
        self.run_btn.setEnabled(False)
        self.assemble_btn.setEnabled(False)

        # Создание и запуск потока выполнения
        self.execution_thread = ExecutionThread(
            self.assembler,
            self.interpreter,
            self.code_editor.toPlainText()
        )
        self.execution_thread.execution_finished.connect(self.on_execution_finished)
        self.execution_thread.memory_updated.connect(self.on_memory_updated)
        self.execution_thread.start()

        self.status_display.append("Начало выполнения программы...")

    def on_execution_finished(self, message):
        """Обработка завершения выполнения"""
        self.run_btn.setEnabled(True)
        self.assemble_btn.setEnabled(True)
        self.status_display.append(message)
        self.update_registers_display()

        # Показ диалога завершения
        QMessageBox.information(self, "Выполнение завершено", message)

    def on_memory_updated(self):
        """Обработка обновления памяти"""
        self.update_memory_display()

    def load_program(self):
        """Загрузка программы из файла"""
        file_name, _ = QFileDialog.getOpenFileName(
            self, "Загрузить программу", "", "CSV файлы (*.csv);;Все файлы (*)"
        )

        if file_name:
            try:
                with open(file_name, 'r', encoding='utf-8') as f:
                    content = f.read()
                self.code_editor.setPlainText(content)
                self.status_display.append(f"Загружена программа: {file_name}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка загрузки", str(e))

    def save_program(self):
        """Сохранение программы в файл"""
        file_name, _ = QFileDialog.getSaveFileName(
            self, "Сохранить программу", "program.csv", "CSV файлы (*.csv);;Все файлы (*)"
        )

        if file_name:
            try:
                with open(file_name, 'w', encoding='utf-8') as f:
                    f.write(self.code_editor.toPlainText())
                self.status_display.append(f"Программа сохранена: {file_name}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка сохранения", str(e))

    def save_memory_dump(self):
        """Сохранение дампа памяти в файл"""
        file_name, _ = QFileDialog.getSaveFileName(
            self, "Сохранить дамп памяти", "memory_dump.xml", "XML файлы (*.xml);;Все файлы (*)"
        )

        if file_name:
            try:
                start_addr = self.start_addr_spin.value()
                end_addr = self.end_addr_spin.value()
                self.interpreter.dump_memory(file_name, start_addr, end_addr)
                self.status_display.append(f"Дамп памяти сохранен: {file_name}")
            except Exception as e:
                QMessageBox.critical(self, "Ошибка сохранения", str(e))

    def load_example(self):
        """Загрузка примера программы"""
        examples = {
            "Копирование массива": """# Программа копирования массива
LOAD, 0
READ, 1000
WRITE, 2000
LOAD, 1
READ, 1001
WRITE, 2001""",

            "Вычисление sgn()": self.get_default_program(),

            "Тестовые команды": """# Тестовые команды из спецификации
LOAD, 700
READ, 159
WRITE, 873
SGN, 756"""
        }

        example_name, ok = QInputDialog.getItem(
            self, "Выбор примера", "Выберите пример программы:",
            list(examples.keys()), 0, False
        )

        if ok and example_name:
            self.code_editor.setPlainText(examples[example_name])
            self.status_display.append(f"Загружен пример: {example_name}")

    def update_memory_display(self):
        """Обновление отображения памяти"""
        start_addr = self.start_addr_spin.value()
        end_addr = self.end_addr_spin.value()

        row_count = end_addr - start_addr
        self.memory_table.setRowCount(row_count)

        for i in range(row_count):
            addr = start_addr + i
            if addr < len(self.interpreter.data_memory):
                value = self.interpreter.data_memory[addr]

                # Адрес
                addr_item = QTableWidgetItem(f"{addr} (0x{addr:X})")
                addr_item.setFlags(addr_item.flags() & ~Qt.ItemIsEditable)
                self.memory_table.setItem(i, 0, addr_item)

                # Значение
                value_item = QTableWidgetItem(str(value))
                value_item.setFlags(value_item.flags() & ~Qt.ItemIsEditable)
                self.memory_table.setItem(i, 1, value_item)

                # Шестнадцатеричное значение
                hex_item = QTableWidgetItem(f"0x{value & 0xFFFFFFFF:X}")
                hex_item.setFlags(hex_item.flags() & ~Qt.ItemIsEditable)
                self.memory_table.setItem(i, 2, hex_item)

    def update_registers_display(self):
        """Обновление отображения регистров"""
        registers_info = f"""Аккумулятор (ACC): {self.interpreter.acc}
Счетчик команд (PC): {self.interpreter.pc}
Выполнено команд: {self.interpreter.instructions_executed}

Состояние: {"Выполняется" if self.interpreter.running else "Остановлен"}"""

        self.registers_display.setPlainText(registers_info)

    def display_code_memory(self):
        """Отображение памяти команд"""
        self.code_memory_table.setRowCount(len(self.interpreter.code_memory))

        for i, cmd in enumerate(self.interpreter.code_memory):
            # Адрес
            addr_item = QTableWidgetItem(f"{i} (0x{i:X})")
            addr_item.setFlags(addr_item.flags() & ~Qt.ItemIsEditable)
            self.code_memory_table.setItem(i, 0, addr_item)

            # Бинарный код
            binary = cmd.to_binary()
            hex_str = ' '.join(f'{b:02X}' for b in binary)
            code_item = QTableWidgetItem(hex_str)
            code_item.setFlags(code_item.flags() & ~Qt.ItemIsEditable)
            self.code_memory_table.setItem(i, 1, code_item)

            # Мнемоника
            mnemonic = cmd.cmd_type.name
            mnemonic_item = QTableWidgetItem(mnemonic)
            mnemonic_item.setFlags(mnemonic_item.flags() & ~Qt.ItemIsEditable)
            self.code_memory_table.setItem(i, 2, mnemonic_item)

            # Операнд
            operand_item = QTableWidgetItem(str(cmd.operand))
            operand_item.setFlags(operand_item.flags() & ~Qt.ItemIsEditable)
            self.code_memory_table.setItem(i, 3, operand_item)


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')  # Кроссплатформенный стиль

    window = UVMGUI()
    window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()