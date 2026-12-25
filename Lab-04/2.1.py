A =int(input("Введите число A: "))
B = int(input("Введите число B: "))
C = int(input("Введите число C: "))
if A >= B and A >= C:
    maxi = A
elif B >= A and B >= C:
    maxi = B
else:
    maxi = C
if A <= B and A <= C:
    mini = A
elif B <= A and B <= C:
    mini = B
else:
    mini = C
print(maxi, mini)