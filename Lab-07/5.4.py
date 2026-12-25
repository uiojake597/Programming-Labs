def t4_part1(n):
    return [i * 11 for i in range(1, n + 1)]


def t4_part2():
    o = [[1, 10], [2, 20], [3, 30], [4, 40]]
    result = []
    for s in o:
        result.extend(s)
    return result


def t4_part3(n):
    nested = [[i, i * 10] for i in range(1, n + 1)]
    result = []
    for sublist in nested:
        result.extend(sublist)
    return result


def t4_part4():
    numbers = list(range(1, 21))
    return [x ** 2 if x % 2 == 0 else x + 2 for x in numbers]


def t4():
    n = int(input("Введите n для частей 1 и 3: "))

    print("1. Список [11, 22, 33, ...]:", t4_part1(n))
    print("2. Распакованный список:", t4_part2())
    print("3. Созданный и распакованный:", t4_part3(n))
    print("4. Обработанные числа 1-20:", t4_part4())



t4()