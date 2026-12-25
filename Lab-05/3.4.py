def func():
    A = int(input("Введите нижнюю границу: "))
    B = int(input("Введите верхнюю границу: "))
    while True:
        num = int(input("Введите число: "))
        if A <= num <= B:
            print("Число корректное")
            break
        else:
            print("чмсло неверное ")
func()
