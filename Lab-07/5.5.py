import random
def t5():
    def create_list_random(n):
        return [random.randint(0, 10) for _ in range(n)]
    lst = create_list_random(15)
    print("Список:", lst)

    mini = min(lst)
    mini_index = lst.index(mini)
    print(f"1. Минимальный: {mini}, индекс: {mini_index}")

    m = max(lst)
    m_index = lst.index(m)
    print(f"2. Максимальный: {m}, индекс: {m_index}")

    print(f"3. Количество элементов: {len(lst)}")

    print("4. Частота элементов:")
    unique_elements = []
    for x in lst:
        if x not in unique_elements:
            unique_elements.append(x)

    for x in unique_elements:
        count = lst.count(x)
        print(f"   {x}: {count} раз")


t5()