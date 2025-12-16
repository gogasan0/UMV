#!/usr/bin/env python3
"""
Сборочный скрипт для УВМ на всех платформах
"""

import os
import sys
import shutil
import subprocess
import platform
from pathlib import Path


class UVMBuilder:
    """Сборщик проекта УВМ"""

    def __init__(self):
        self.project_root = Path(__file__).parent
        self.build_dir = self.project_root / "build"
        self.dist_dir = self.project_root / "dist"

        # Создаем директории
        self.build_dir.mkdir(exist_ok=True)
        self.dist_dir.mkdir(exist_ok=True)

        # Определяем текущую платформу
        self.current_platform = platform.system().lower()

    def clean(self):
        """Очистка предыдущих сборок"""
        print("Очистка предыдущих сборок...")
        if self.build_dir.exists():
            shutil.rmtree(self.build_dir)
        if self.dist_dir.exists():
            shutil.rmtree(self.dist_dir)

        self.build_dir.mkdir()
        self.dist_dir.mkdir()

    def build_cli(self):
        """Сборка CLI версии"""
        print("\n=== Сборка CLI версии ===")

        # Создаем исполняемый файл для CLI
        cli_files = [
            "main.py",
            "assembler.py",
            "interpreter.py",
            "test_programs"
        ]

        cli_dir = self.dist_dir / "uvm_cli"
        cli_dir.mkdir(exist_ok=True)

        # Копируем файлы
        for file_name in cli_files:
            src = self.project_root / file_name
            if src.exists():
                if src.is_dir():
                    shutil.copytree(src, cli_dir / file_name, dirs_exist_ok=True)
                else:
                    shutil.copy2(src, cli_dir / file_name)

        # Создаем README для CLI
        self._create_cli_readme(cli_dir)

        # Создаем скрипты запуска
        self._create_launch_scripts(cli_dir)

        print(f"CLI версия собрана в: {cli_dir}")

    def build_gui(self):
        """Сборка GUI версии"""
        print("\n=== Сборка GUI версии ===")

        gui_files = [
            "gui_app.py",
            "assembler.py",
            "interpreter.py",
            "test_programs"
        ]

        gui_dir = self.dist_dir / "uvm_gui"
        gui_dir.mkdir(exist_ok=True)

        # Копируем файлы
        for file_name in gui_files:
            src = self.project_root / file_name
            if src.exists():
                if src.is_dir():
                    shutil.copytree(src, gui_dir / file_name, dirs_exist_ok=True)
                else:
                    shutil.copy2(src, gui_dir / file_name)

        # Создаем README для GUI
        self._create_gui_readme(gui_dir)

        # Создаем скрипты запуска
        self._create_gui_launch_scripts(gui_dir)

        # Для Windows создаем exe
        if self.current_platform == "windows":
            self._build_windows_exe(gui_dir)

        print(f"GUI версия собрана в: {gui_dir}")

    def build_web(self):
        """Сборка Web версии"""
        print("\n=== Сборка Web версии ===")

        web_src = self.project_root / "web_uvm"
        if not web_src.exists():
            print("Web исходники не найдены. Создаем...")
            web_src.mkdir()
            # Здесь должна быть генерация web версии
            # В реальном проекте здесь будет полная сборка WASM

        web_dir = self.dist_dir / "uvm_web"
        if web_src.exists():
            shutil.copytree(web_src, web_dir, dirs_exist_ok=True)
            print(f"Web версия собрана в: {web_dir}")
        else:
            print("Web версия не собрана: исходники отсутствуют")

    def build_all(self):
        """Полная сборка всех версий"""
        self.clean()
        self.build_cli()
        self.build_gui()
        self.build_web()

        print(f"\n=== Сборка завершена ===")
        print(f"Все артефакты в: {self.dist_dir}")

        # Создаем архив
        self._create_archive()

    def _create_cli_readme(self, target_dir):
        """Создание README для CLI версии"""
        readme_content = """# Учебная Виртуальная Машина - CLI версия

## Использование

### Ассемблирование программы:
python main.py assemble <input.csv> <output.bin> [--test]

### Выполнение программы:
python main.py interpret <program.bin> <memory_dump.xml> [start_addr end_addr]

### Запуск тестов:
python main.py test

## Примеры программ:
Смотрите в папке test_programs/
"""

        with open(target_dir / "README.md", "w", encoding="utf-8") as f:
            f.write(readme_content)

    def _create_gui_readme(self, target_dir):
        """Создание README для GUI версии"""
        readme_content = """# Учебная Виртуальная Машина - GUI версия

## Запуск:
python gui_app.py

## Требования:
- Python 3.7+
- PyQt5

## Установка зависимостей:
pip install PyQt5

## Особенности:
- Редактор кода с подсветкой синтаксиса
- Просмотр памяти команд и данных
- Визуализация регистров
- Сохранение/загрузка программ
- Дамп памяти в XML формате
"""

        with open(target_dir / "README.md", "w", encoding="utf-8") as f:
            f.write(readme_content)

    def _create_launch_scripts(self, target_dir):
        """Создание скриптов запуска для разных платформ"""

        # Windows batch файл
        if self.current_platform == "windows":
            bat_content = """@echo off
python main.py %*
pause
"""
            with open(target_dir / "uvm.bat", "w", encoding="utf-8") as f:
                f.write(bat_content)

        # Linux/Mac bash скрипт
        else:
            sh_content = """#!/bin/bash
python3 main.py "$@"
"""
            with open(target_dir / "uvm.sh", "w", encoding="utf-8") as f:
                f.write(sh_content)
            os.chmod(target_dir / "uvm.sh", 0o755)

    def _create_gui_launch_scripts(self, target_dir):
        """Создание скриптов запуска для GUI"""

        # Windows batch файл
        if self.current_platform == "windows":
            bat_content = """@echo off
python gui_app.py
pause
"""
            with open(target_dir / "uvm_gui.bat", "w", encoding="utf-8") as f:
                f.write(bat_content)

        # Linux/Mac bash скрипт
        else:
            sh_content = """#!/bin/bash
python3 gui_app.py
"""
            with open(target_dir / "uvm_gui.sh", "w", encoding="utf-8") as f:
                f.write(sh_content)
            os.chmod(target_dir / "uvm_gui.sh", 0o755)

    def _build_windows_exe(self, target_dir):
        """Создание exe файла для Windows (используя PyInstaller)"""
        print("Создание Windows EXE...")

        try:
            import PyInstaller.__main__

            # Создаем spec файл для PyInstaller
            spec_content = f"""
# -*- mode: python ; coding: utf-8 -*-
import sys
sys.setrecursionlimit(5000)

block_cipher = None

a = Analysis(['gui_app.py'],
             pathex=['{target_dir}'],
             binaries=[],
             datas=[('test_programs', 'test_programs')],
             hiddenimports=['PyQt5', 'PyQt5.QtCore', 'PyQt5.QtWidgets', 'PyQt5.QtGui'],
             hookspath=[],
             runtime_hooks=[],
             excludes=[],
             win_no_prefer_redirects=False,
             win_private_assemblies=False,
             cipher=block_cipher,
             noarchive=False)
pyz = PYZ(a.pure, a.zipped_data,
             cipher=block_cipher)

exe = EXE(pyz,
          a.scripts,
          a.binaries,
          a.zipfiles,
          a.datas,
          [],
          name='UVM_GUI',
          debug=False,
          bootloader_ignore_signals=False,
          strip=False,
          upx=True,
          upx_exclude=[],
          runtime_tmpdir=None,
          console=False,
          icon=None)
"""

            spec_file = target_dir / "uvm_gui.spec"
            with open(spec_file, "w", encoding="utf-8") as f:
                f.write(spec_content)

            # Запускаем PyInstaller
            subprocess.run([
                "pyinstaller",
                "--onefile",
                "--windowed",
                "--name", "UVM_GUI",
                "--add-data", f"test_programs;test_programs",
                "gui_app.py"
            ], cwd=target_dir)

            # Копируем exe в dist
            exe_src = target_dir / "dist" / "UVM_GUI.exe"
            if exe_src.exists():
                shutil.copy2(exe_src, self.dist_dir / "UVM_GUI.exe")
                print(f"EXE файл создан: {self.dist_dir / 'UVM_GUI.exe'}")

        except ImportError:
            print("PyInstaller не установлен. Пропускаем создание EXE.")
            print("Установите: pip install pyinstaller")
        except Exception as e:
            print(f"Ошибка создания EXE: {e}")

    def _create_archive(self):
        """Создание архивов для распространения"""
        import tarfile
        import zipfile

        print("\nСоздание архивов для распространения...")

        # Для Linux/Mac
        if self.current_platform != "windows":
            with tarfile.open(self.dist_dir / "uvm_linux.tar.gz", "w:gz") as tar:
                tar.add(self.dist_dir / "uvm_cli", arcname="uvm_cli")
                tar.add(self.dist_dir / "uvm_gui", arcname="uvm_gui")
                if (self.dist_dir / "uvm_web").exists():
                    tar.add(self.dist_dir / "uvm_web", arcname="uvm_web")

            print(f"Создан архив: {self.dist_dir / 'uvm_linux.tar.gz'}")

        # Для Windows
        with zipfile.ZipFile(self.dist_dir / "uvm_windows.zip", "w", zipfile.ZIP_DEFLATED) as zipf:
            # Добавляем CLI версию
            cli_dir = self.dist_dir / "uvm_cli"
            for root, dirs, files in os.walk(cli_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, self.dist_dir)
                    zipf.write(file_path, arcname)

            # Добавляем GUI версию
            gui_dir = self.dist_dir / "uvm_gui"
            for root, dirs, files in os.walk(gui_dir):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, self.dist_dir)
                    zipf.write(file_path, arcname)

            # Добавляем EXE если есть
            exe_file = self.dist_dir / "UVM_GUI.exe"
            if exe_file.exists():
                zipf.write(exe_file, "UVM_GUI.exe")

        print(f"Создан архив: {self.dist_dir / 'uvm_windows.zip'}")


def main():
    """Точка входа сборщика"""
    builder = UVMBuilder()

    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        if command == "clean":
            builder.clean()
        elif command == "cli":
            builder.build_cli()
        elif command == "gui":
            builder.build_gui()
        elif command == "web":
            builder.build_web()
        elif command == "all":
            builder.build_all()
        else:
            print(f"Неизвестная команда: {command}")
            print("Использование: python build.py [clean|cli|gui|web|all]")
    else:
        # Сборка всего по умолчанию
        builder.build_all()


if __name__ == "__main__":
    main()