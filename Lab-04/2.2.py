import math
a = int(input("a: "))
b = int(input("b: "))
c = int(input("c: "))

if a == 0:
    if b == 0:
        if c == 0:
            print("Бесконечно много корней")
        else:
            print("Корней нет")
    else:
        x = -c / b
        print("Корень один: ", x)
else:
    D = b**2 - 4*a*c
    if D < 0:
        print("Корней нет")
    elif D == 0:
        x = -b / (2*a)
        print("Корень один: ", x)
    else:
        x1 = (-b + math.sqrt(D)) / (2*a)
        x2 = (-b - math.sqrt(D)) / (2*a)
        print("Два корня: ", x1,"и", x2)