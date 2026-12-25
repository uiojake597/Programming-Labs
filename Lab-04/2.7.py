t = int(input("Введите время t (0-59 минут): "))
if 0 <= t <= 59:
     cvet= t % 5
     if cvet < 3:
        print("Зеленый")
     else:
        print("Красный")