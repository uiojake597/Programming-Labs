def separate_positives(lst):

    left = 0
    right = len(lst) - 1

    while left <= right:
        if lst[left] > 0:
            left += 1
        else:
            lst[left], lst[right] = lst[right], lst[left]
            right -= 1

    return lst


def t6():
    lst = [1.5, -2.3, 0, 4.7, -1.8, 0, 3.2, -5.1]

    print("Исходный список:", lst)
    print("После разделения положительных и остальных:", separate_positives(lst.copy()))


t6()