def sum_after_max(lst):
    if not lst:
        return 0

    max_index = 0
    for i in range(1, len(lst)):
        if lst[i] > lst[max_index]:
            max_index = i

    total = 0
    for i in range(max_index + 1, len(lst)):
        total += lst[i]

    return total


def product_after_second_neg(lst):
    neg_indices = []
    for i in range(len(lst)):
        if lst[i] < 0:
            neg_indices.append(i)

    if len(neg_indices) < 2:
        return 0

    target_index = neg_indices[-2]

    product = 1
    for i in range(target_index + 1, len(lst)):
        product *= lst[i]

    return product


def demo_task3():
    lst = [2, -3, 5, -1, 4, -2, 6, 3]

    print("Список:", lst)
    print(f"Сумма после первого максимума: {sum_after_max(lst)}")
    print(f"Произведение после предпоследнего отрицательного: {product_after_second_neg(lst)}")


demo_task3()