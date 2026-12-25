import random


def lessC(lst, C):
    count = 0
    for num in lst:
        if num < C:
            count += 1
    return count


def sumlst(lst):
    total = 0
    for num in lst:
        total += abs(num)
    return total


def productlst(lst):
    product = 1
    for i in range(1, len(lst), 2):  # начинаем с 1, шаг 2
        product *= lst[i]
    return product


def t1():
    lst = [1.5, -2.3, 4.7, -1.8, 3.2, -5.1, 2.9, 0.5, -3.4, 6.1]
    C = float(input("Введите число C: "))

    print("Список:", lst)
    print(f"1.1. Количество элементов меньше {C}: {lessC(lst, C)}")
    print(f"1.2. Сумма модулей элементов: {sumlst(lst)}")
    print(f"1.3. Произведение элементов с нечетными индексами: {productlst(lst)}")

t1()