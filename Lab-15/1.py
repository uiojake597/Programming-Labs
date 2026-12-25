import os
import shutil
from datetime import datetime

def create_file():
    name = input("Введите имя файла: ")
    try:
        with open(name, 'w', encoding='utf-8') as f:
            f.write("")
        print(f"Файл '{name}' создан.")
    except Exception as e:
        print("Ошибка:", e)

def delete_file():
    name = input("Введите имя файла для удаления: ")
    if os.path.exists(name):
        try:
            os.remove(name)
            print(f"Файл '{name}' удалён.")
        except Exception as e:
            print("Ошибка:", e)
    else:
        print("Файл не найден.")

def read_file():
    name = input("Введите имя файла: ")
    if os.path.exists(name):
        try:
            with open(name, 'r', encoding='utf-8') as f:
                print(f.read())
        except Exception as e:
            print("Ошибка чтения:", e)
    else:
        print("Файл не найден.")

def edit_file():
    name = input("Введите имя файла: ")
    if os.path.exists(name):
        try:
            with open(name, 'r', encoding='utf-8') as f:
                print("Текущее содержимое:")
                print(f.read())
            text = input("\nВведите новый текст (или допишите): ")
            with open(name, 'a', encoding='utf-8') as f:
                f.write(text + "\n")
            print("Файл обновлён.")
        except Exception as e:
            print("Ошибка:", e)
    else:
        print("Файл не найден.")

def search_files():
    print("\nПоиск файлов:")
    print("1. По части названия")
    print("2. По расширению")
    print("3. По дате создания/изменения")
    print("4. По размеру")
    choice = input("Выберите критерий: ")

    path = input("Введите путь для поиска (или . для текущей папки): ") or "."

    if choice == "1":
        name_part = input("Часть названия: ")
        for root, dirs, files in os.walk(path):
            for file in files:
                if name_part.lower() in file.lower():
                    print(os.path.join(root, file))

    elif choice == "2":
        ext = input("Расширение (например .txt): ")
        for root, dirs, files in os.walk(path):
            for file in files:
                if file.endswith(ext):
                    print(os.path.join(root, file))

    elif choice == "3":
        date_str = input("Дата (ГГГГ-ММ-ДД): ")
        try:
            target_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            for root, dirs, files in os.walk(path):
                for file in files:
                    fullpath = os.path.join(root, file)
                    mtime = datetime.fromtimestamp(os.path.getmtime(fullpath)).date()
                    if mtime == target_date:
                        print(fullpath)
        except:
            print("Неверный формат даты")

    elif choice == "4":
        size = int(input("Размер в байтах: "))
        for root, dirs, files in os.walk(path):
            for file in files:
                if os.path.getsize(os.path.join(root, file)) >= size:
                    print(os.path.join(root, file))

def file_manager():
    while True:
        print("\n=== Файловый менеджер ===")
        print("1. Создать файл")
        print("2. Удалить файл")
        print("3. Прочитать файл")
        print("4. Изменить файл")
        print("5. Поиск файлов")
        print("0. Выход")
        choice = input("Выберите действие: ")

        if choice == '1': create_file()
        elif choice == '2': delete_file()
        elif choice == '3': read_file()
        elif choice == '4': edit_file()
        elif choice == '5': search_files()
        elif choice == '0': break
        else: print("Неверный выбор")

if __name__ == "__main__":
    file_manager()