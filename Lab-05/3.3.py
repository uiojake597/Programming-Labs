def func():
    Z = int(input("количество бочонков: "))
    summa = Z * (Z + 1) // 2
    sum_ = 0
    for i in range(Z - 1):
        num = int(input())
        sum_ += num
    lost = summa - sum_
    print(lost)
func()