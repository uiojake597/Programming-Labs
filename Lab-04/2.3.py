A = int(input("A: "))
B = int(input("B: "))
C = int(input("C: "))
if A > 0 and B > 0 and C > 0:
    if (A + B > C) and (A + C > B) and (B + C > A): #проверяем неравенство
        print("Да")
        if A == B == C:
            print("Равносторонний")
        elif A == B or A == C or B == C:
            print("Равнобедренный")
        else:
            print("Разносторонний")
    else:
        print("Нет")
else:
    print("Нет")
1