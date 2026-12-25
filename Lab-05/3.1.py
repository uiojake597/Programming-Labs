def table(N):
    for i in range(1, 11):
        print(f"{i} x {N} = {i * N}")
N = int(input())
table(N)