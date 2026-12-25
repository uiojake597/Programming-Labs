import csv

def read_csv_reader(filename):
    print("=== Способ 1: csv.reader ===")
    with open(filename, encoding='utf-8') as f:
        reader = csv.reader(f)
        headers = next(reader) 
        print("Заголовки:", headers)
        print()
        for i, row in enumerate(reader, 1):
            print(f"Строка {i}: {row}")
            if i >= 5:
                print("... (показаны только первые 5 строк)")
                break

def read_csv_dictreader(filename):
    print("\n=== Способ 2: csv.DictReader ===")
    with open(filename, encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for i, row in enumerate(reader, 1):
            print(f"Строка {i}:")
            for key, value in row.items():
                print(f"  {key}: {value}")
            print()
            if i >= 3:
                print("... (показаны только первые 3 строки)")
                break


filename = "data.csv"
read_csv_reader(filename)
read_csv_dictreader(filename)