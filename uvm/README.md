Учебная Виртуальная Машина (УВМ)
Язык ассемблера УВМ

Язык ассемблера УВМ использует формат CSV (Comma-Separated Values). Каждая строка представляет одну команду.
Формат команд:
text

МНЕМОНИКА, ОПЕРАНД

Поддерживаемые команды:

    Загрузка константы в аккумулятор
    text

LOAD, <константа>

    Константа: 12-битное значение (0-4095)

    Код операции: 36

Чтение из памяти в аккумулятор
text

READ, <адрес>

    Адрес: 16-битный адрес памяти (0-65535)

    Код операции: 38

Запись аккумулятора в память
text

WRITE, <адрес>

    Адрес: 16-битный адрес памяти (0-65535)

    Код операции: 61

Унарная операция sgn()
text

SGN, <смещение>

        Смещение: 12-битное значение (0-4095)

        Код операции: 29

        Выполняет: ACC = sgn(MEM[ACC + смещение])

Формат чисел:

    Десятичные: 700

    Шестнадцатеричные: 0x2BC

Комментарии:

Строки, начинающиеся с #, игнорируются.
Пример программы:
csv

# Загружаем константу 100 в аккумулятор
LOAD, 100

# Записываем значение аккумулятора по адресу 500
WRITE, 500

# Читаем значение из адреса 200 в аккумулятор
READ, 200

# Вычисляем sgn() по смещению 50 от текущего адреса в аккумуляторе
SGN, 50

Использование ассемблера:
bash

# Ассемблирование программы
python main.py assemble program.csv program.bin

# Ассемблирование с выводом отладочной информации
python main.py assemble program.csv program.bin --test

# Выполнение программы
python main.py interpret program.bin memory_dump.xml [начальный_адрес конечный_адрес]

# Запуск тестов
python main.py test

# Запуск GUI версии
python gui_app.py

Тестовые примеры из спецификации:

    LOAD 700 → 0x24, 0xAF, 0x00

    READ 159 → 0xE6, 0x27, 0x00

    WRITE 873 → 0x7D, 0xDA, 0x00

    SGN 756 → 0x1D, 0xBD, 0x00

Структура команд:

Каждая команда занимает 3 байта:
text

Байт 0: [AAAAAABB] - младшие биты A и старшие биты B
Байт 1: [BBBBBBBB] - средние биты B
Байт 2: [BBBBBBBB] - старшие биты B (для 16-битных адресов)

Где:

    A (6 бит): код операции

    B (12 или 16 бит): операнд

Тестовая задача:

Программа test_programs/sgn_vector.csv решает тестовую задачу:

    Выполняет поэлементно команду sgn() над вектором длины 10

    Результат записывает в исходный вектор

    Исходные данные: [5, -3, 0, 10, -7, 2, -1, 0, 8, -4]

    Ожидаемый результат: [1, -1, 0, 1, -1, 1, -1, 0, 1, -1]

Для проверки:
bash

python main.py assemble test_programs/sgn_vector.csv sgn.bin
python main.py interpret sgn.bin result.xml 1000 1010

Структура проекта:
text

uvm/
├── assembler.py          # Ассемблер
├── interpreter.py        # Интерпретатор
├── main.py              # CLI интерфейс
├── gui_app.py           # GUI приложение
├── build.py             # Сборочный скрипт
├── requirements.txt     # Зависимости Python
├── README.md           # Документация
├── test_programs/      # Тестовые программы
│   ├── all_tests.csv
│   ├── copy_array.csv
│   ├── sgn_vector.csv
│   ├── complex_calc.csv
│   ├── memory_operations.csv
│   └── conditional_logic.csv
└── web_uvm/           # Web версия
    └── index.html

Установка:

    Установите Python 3.7 или выше

    Установите зависимости:
    bash

pip install -r requirements.txt

Для GUI версии установите PyQt5:
bash

pip install PyQt5

Поддерживаемые платформы:

    Windows: CLI, GUI (PyQt5), Web

    Linux: CLI, GUI (PyQt5), Web

    Web/WASM: Упрощенная версия на HTML/JavaScript

Сборка для всех платформ:
bash

# Полная сборка (CLI, GUI, Web)
python build.py all

# Сборка только GUI
python build.py gui

# Очистка сборок
python build.py clean

Лицензия:

Проект предназначен для учебных целей.