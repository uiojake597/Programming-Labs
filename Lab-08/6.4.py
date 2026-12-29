import random

def replace_zeros(lst):
    for i in range(len(lst)):
        if lst[i] == 0:
            lst[i] = random.randint(-10, -1)
    # список изменяется на месте, возвращать его не обязательно

def negate_even(lst):
    for i in range(len(lst)):
        if lst[i] % 2 == 0 and lst[i] != 0:
            lst[i] = -lst[i]
    # ноль не заменяем


# Демонстрация
lst1 = [5, 0, -3, 0, 7, -1, 0, 2]
replace_zeros(lst1)
print("После замены нулей:", lst1)

lst2 = [4, -6, 0, 3, -8, 10, 0, 5]
negate_even(lst2)
print("После замены чётных на противоположные:", lst2)