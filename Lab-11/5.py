import re

def to_gost(records):
    result = []
    for record in records:
        m = re.match(r'(\S+)\s+(\S+)\s+(\S+)\.\s+(.+)', record)
        if m:
            name, patronymic, surname, title = m.groups()
            new_record = f"{surname}, {name[0]}. {patronymic[0]}. {title}"
            result.append(new_record)
    return result

n = int(input("Количество записей: "))
data = [input() for _ in range(n)]
for line in to_gost(data):
    print(line)