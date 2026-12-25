def t2():


    s = input("Введите строку: ")

    if len(s) == 0:
        print("Строка пуста")
    else:
        f1 = s[0] #первый
        last = s[-1] #последний
        print(f1, last)


t2()