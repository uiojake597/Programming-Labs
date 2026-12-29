x = float(input())
y = float(input())

if (x * x + y * y <= 1) or (x <= 0 and y <= 0 and x + y >= -2):
    print("Да")
else:
    print("Нет")