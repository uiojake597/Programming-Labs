def quick_sort(lst, low, high):
    if low < high:
        pivot = lst[high]
        i = low - 1
        for j in range(low, high):
            if lst[j] <= pivot:
                i += 1
                lst[i], lst[j] = lst[j], lst[i]
        lst[i + 1], lst[high] = lst[high], lst[i + 1]
        pivot_index = i + 1
        quick_sort(lst, low, pivot_index - 1)
        quick_sort(lst, pivot_index + 1, high)