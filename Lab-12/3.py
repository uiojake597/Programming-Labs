import csv


def create_and_sum_csv():
    data = [
        [10, 20, 30],
        [5, 15, 25, 35],
        [100, 200],
        [7, 8, 9, 10, 11]
    ]

    with open("numbers.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(data)

    total_sum = 0
    print("Суммы по строкам:")

    with open("numbers.csv", encoding="utf-8") as f:
        reader = csv.reader(f)
        for i, row in enumerate(reader, 1):
            numbers = [int(x) for x in row]
            row_sum = sum(numbers)
            total_sum += row_sum
            print(f"Строка {i}: {numbers} → сумма = {row_sum}")

    print(f"\nОбщий итог: {total_sum}")


create_and_sum_csv()