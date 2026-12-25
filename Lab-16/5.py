from collections import Counter


def rarest_number():

    print("Введите последовательность чисел через пробел:")
    try:
        numbers = list(map(int, input().strip().split()))
    except:
        print("Ошибка ввода! Введите числа через пробел.")
        return

    if not numbers:
        print("Последовательность пуста")
        return

    count = Counter(numbers)

    min_frequency = min(count.values())

    for num, freq in count.items():
        if freq == min_frequency:
            print(num)
            return


if __name__ == "__main__":

    print("Пример 1:")
    test1 = [1, 2, 2, 3, 3, 3, 4, 4, 4, 4, 5]
    print("Ввод:", test1)
    count1 = Counter(test1)
    min_freq = min(count1.values())
    for n, f in count1.items():
        if f == min_freq:
            print(n, f"({f} раз)")
            break

    print("\n" + "=" * 50)

    print("Пример 2:")
    test2 = [10, 10, 20, 20, 20, 30, 40, 40]
    print("Ввод:", test2)
    count2 = Counter(test2)
    min_freq = min(count2.values())
    for n, f in count2.items():
        if f == min_freq:
            print(n, f"({f} раз)")
            break

    print("\n" + "=" * 50)

    rarest_number()