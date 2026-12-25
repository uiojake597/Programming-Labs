def t6():

    string = input("Введите строку из слов: ")
    words = string.split()

    sorted_asc = sorted(words)
    result1 = "***".join(sorted_asc)
    print("1. По возрастанию:", result1)

    sorted_desc = sorted(words, reverse=True)
    result2 = "+++".join(sorted_desc)
    print("2. По убыванию:", result2)


t6()