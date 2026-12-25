from collections import deque


def rearrange_deque(d):

    negatives = deque()
    non_negatives = deque()

    while d:
        num = d.popleft()
        if num < 0:
            negatives.append(num)
        else:
            non_negatives.append(num)

    result = negatives + non_negatives

    return result


if __name__ == "__main__":

    print("Пример 1:")
    d1 = deque([-5, 3, -2, 0, 7, -1, 4])
    print("Исходный дек: ", list(d1))

    result1 = rearrange_deque(d1)
    print("Это дек")
    print(list(result1))

    print("\n" + "=" * 50)

    print("Пример 2:")
    d2 = deque([10, -1, -20, 5, 0, -3, 8])
    print("Исходный дек: ", list(d2))

    result2 = rearrange_deque(d2)
    print("Это дек")
    print(list(result2))

    print("\n" + "=" * 50)

    print("Пример 3 (только неотрицательные):")
    d3 = deque([0, 4, 0, 2])
    print("Исходный дек: ", list(d3))
    result3 = rearrange_deque(d3)
    print("Это дек")
    print(list(result3))