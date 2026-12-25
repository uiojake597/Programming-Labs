#import random
#def create_list_random(n):
#   return [random.randint(0, 10) for _ in range(n)]
#def t2():
    #lst = create_list_random(10)
    #print("Исходный список:", lst)
def t3():

    lst = list(range(1, 9))
    print("Исходный список:", lst)
    k1 = int(input("Введите k1: "))
    k2 = int(input("Введите k2: "))

    l = lst[:k1]
    m = lst[k1:k2]
    r = lst[k2:]

    result = r + m + l
    print("Результат:", result)


t3()