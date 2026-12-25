import random

def create_list_range(n):
    return list(range(n))

def create_list_random(n):
    return [random.randint(0, 10) for _ in range(n)]


def create_list_from_string(string):
    return [int(x) for x in string.split()]


def t1():
    n = int(input("Введите количество элементов n: "))
    print("1. Список с range():", create_list_range(n))
    print("2. Список случайных чисел:", create_list_random(n))
    string = input("Введите числа через пробел: ")
    print("3. Список из строки:", create_list_from_string(string))

t1()