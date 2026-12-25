import argparse
import os
import sys

def write_text_to_file(text, filename):
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(text)
    print(f"Текст записан в файл: {filename}")

def read_file_content(filename):
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"Содержимое файла '{filename}':\n{content}")
    except FileNotFoundError:
        print(f"Ошибка: файл '{filename}' не найден.", file=sys.stderr)
        sys.exit(1)

def count_file_stats(filename):
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            lines = f.readlines()
        num_lines = len(lines)
        num_words = sum(len(line.split()) for line in lines)
        print(f"Файл: {filename}")
        print(f"Количество строк: {num_lines}")
        print(f"Количество слов: {num_words}")
    except FileNotFoundError:
        print(f"Ошибка: файл '{filename}' не найден.", file=sys.stderr)
        sys.exit(1)

def main():
    parser = argparse.ArgumentParser(
        description="Утилита для работы с текстовыми файлами (запись, чтение, статистика)."
    )
    parser.add_argument(
        'text', nargs='?', default=None,
        help="Текст, который будет записан в файл (обязателен, если не указаны -r или -c)."
    )
    parser.add_argument(
        '-f', '--file', default='Task1_output.txt',
        help="Имя файла для записи/чтения/аналитики (по умолчанию: Task1_output.txt)."
    )
    parser.add_argument(
        '-r', '--read', action='store_true',
        help="Вывести содержимое указанного файла (файл не изменяется)."
    )
    parser.add_argument(
        '-c', '--count', action='store_true',
        help="Подсчитать количество строк и слов в указанном файле."
    )

    args = parser.parse_args()

    if not args.read and not args.count and args.text is None:
        parser.error("Не передан текст для записи. Укажите текст или используйте -r/--read или -c/--count.")


    if args.read:
        read_file_content(args.file)
    elif args.count:
        count_file_stats(args.file)
    else:
        write_text_to_file(args.text, args.file)

if __name__ == "__main__":
    main()