def func():
    import random
    A = int(input("Введите нижнюю границу: "))
    B = int(input("Введите верхнюю границу: "))
    c = random.randint(A, B)
    while True:
        d = int(input("Угадайте число: "))
        if d == c:
            print("Число угадано")
            break
        elif d < c:
            print("Недолет")
        else:
            print("Перелет")
func()
