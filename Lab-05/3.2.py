def func():
    x = 0.0
    while x <= 10.0:
        if x != 5:  # x>0
            y = (x - 3) / (x - 5)
            print("x = ", x, "y = ", y)
        x += 0.5
func()