y = float(input("Введите угол y (0-360 градусов): "))

if 0 <= y <= 360:

    hours = int(y // 30)
    posle_hours = y % 30
    minutes = int(posle_hours * 2)  # потому что 0.5 градуса = 1 минута

    print("Часов: ", hours , "Минут: ", minutes)
else:
    print(0)