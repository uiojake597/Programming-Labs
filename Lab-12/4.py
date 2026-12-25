import csv
import json


def csv_to_json(csv_filename, json_filename):
    data = []
    with open(csv_filename, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            data.append(row)

    with open(json_filename, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

    print(f"Данные из {csv_filename} сохранены в {json_filename}")


def json_to_csv(json_filename, csv_filename):
    with open(json_filename, encoding="utf-8") as f:
        data = json.load(f)

    if not data:
        print("JSON пустой")
        return

    fieldnames = data[0].keys()

    with open(csv_filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

    print(f"Данные из {json_filename} сохранены в {csv_filename}")


csv_to_json("data.csv", "data.json")
json_to_csv("data.json", "data_from_json.csv")