import random
def create_list_random(n):
    return [random.randint(0, 10) for _ in range(n)]
def t2():
    lst = create_list_random(10)
    print("Исходный список:", lst)
    print("1. Первые три элемента:", lst[:3])
    print("2. Последний элемент:", lst[-1])
    print("3. Со второго до пятого:", lst[1:5])
    print("4. Сумма со 2 по 9:", sum(lst[1:9]))



t2()