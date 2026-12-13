"""Запуск программы работы с морями."""

from pathlib import Path

from sea_app import SeaApp


def main():
    file_path = Path(__file__).with_name("seas.txt")
    SeaApp().run(file_path)


if __name__ == "__main__":
    main()
