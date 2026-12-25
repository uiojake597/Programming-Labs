from collections import deque


def merge_two_queues():

    print("Введите первую возрастающую последовательность чисел (через пробел):")
    try:
        seq1 = list(map(int, input().strip().split()))
        q1 = deque(seq1)
    except:
        print("Ошибка ввода!")
        return

    print("Введите вторую возрастающую последовательность чисел (через пробел):")
    try:
        seq2 = list(map(int, input().strip().split()))
        q2 = deque(seq2)
    except:
        print("Ошибка ввода!")
        return

    result = deque()

    while q1 or q2:
        if not q1:
            result.append(q2.popleft())
        elif not q2:
            result.append(q1.popleft())
        elif q1[0] <= q2[0]:
            result.append(q1.popleft())
        else:
            result.append(q2.popleft())

    print("\nОбъединённая возрастающая очередь:")
    print(" ".join(map(str, result)))


if __name__ == "__main__":

    print("Пример 1:")
    print("Первая:  1 3 5 7 9")
    print("Вторая:  2 4 6 8")
    print("Результат: 1 2 3 4 5 6 7 8 9\n")

    print("Пример 2:")
    print("Первая:  10 20 30")
    print("Вторая:  15 25 35 40")
    print("Результат: 10 15 20 25 30 35 40\n")

    merge_two_queues()