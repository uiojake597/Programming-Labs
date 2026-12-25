def sales_report(data):
    buyers = {}
    for line in data:
        buyer, item, qty, price = line.split()
        qty, price = int(qty), int(price)

        if buyer not in buyers:
            buyers[buyer] = {'items': {}, 'total': 0}

        buyers[buyer]['items'][item] = buyers[buyer]['items'].get(item, 0) + qty
        buyers[buyer]['total'] += qty * price

    return buyers

data = []
while True:
    try:
        line = input()
        if not line.strip():
            break
        data.append(line)
    except EOFError:
        break

report = sales_report(data)
for buyer in sorted(report):
    print(f"{buyer}:")
    for item, qty in report[buyer]['items'].items():
        print(f"{item} {qty}")
    print(f"Расходы: {report[buyer]['total']}\n")