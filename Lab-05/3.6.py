def func():
    N = int(input("Введите количество дней: "))
    min_temp = float('inf') # из-за ограниченности циклов буду использовать положительную бесконечность
    count = 0
    for i in range(N):
        temp = float(input(f"Температура дня {i+1}: "))
        if temp < min_temp:
            min_temp = temp
            count = 1
        elif temp == min_temp:
            count += 1
    print(count)
func()
