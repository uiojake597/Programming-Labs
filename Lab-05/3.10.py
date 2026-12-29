def money(n):
    d = 64
    while d >= 1:
        count = n // d
        if count > 0:
            print(d, "—", count)
        n = n % d
        d = d // 2


n = int(input())
money(n)