def calc_loop(x, eps):
    y = 1.0
    while True:
        new_y = 0.5 * (y + x / y)
        diff = new_y - y
        if diff < eps and diff > -eps:
            return new_y
        y = new_y


def calc_rec(y, x, eps):
    new_y = 0.5 * (y + x / y)
    diff = new_y - y
    if diff < eps and diff > -eps:
        return new_y
    return calc_rec(new_y, x, eps)


x = float(input())
eps = float(input())

print(calc_loop(x, eps))
