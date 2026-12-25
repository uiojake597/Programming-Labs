def factorial_for(N):
    result = 1
    for i in range(2, N+1):
        result *= i
    return result
def factorial_while(N):
    result = 1
    i = 2
    while i <= N:
        result *= i
        i += 1
    return result

def factorial_recursive(N):
    if N <= 1:
        return 1
    return N * factorial_recursive(N-1)

def main():
    N = int(input("Введите N: "))
    print(factorial_for(N))
    print(factorial_while(N))
    print(factorial_recursive(N))
main()
