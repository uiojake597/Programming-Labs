def t1():

    s = input("Введите строку: ")
    dlina = len(s)

    if dlina  < 5:
        print("Короткая")
    elif dlina  <= 10:
        print("Средняя")
    else:
        print("Длинная")

t1()