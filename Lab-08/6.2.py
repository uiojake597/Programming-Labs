# Единая функция для задач 1.1 и 1.2 с использованием списочных выражений
def t2(lst, C):
    # 1.1 через списочное выражение
    count = len([x for x in lst if x < C])

    # 1.2 через списочное выражение?
    total = sum(abs(x) for x in lst)

    return count, total

def t_2():
    lst = [1.5, -2.3, 4.7, -1.8, 3.2, -5.1, 2.9, 0.5, -3.4, 6.1]
    C = float(input("Введите число C: "))

    count, total = t2(lst, C)
    print("Список:", lst)
    print(f"1.1. Количество элементов меньше {C}: {count}")
    print(f"1.2. Сумма модулей элементов: {total}")

t_2()