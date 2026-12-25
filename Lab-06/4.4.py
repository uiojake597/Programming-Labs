def contains_substring(s1, s2):

    return s2 in s1


def t4():

    s1 = input("Введите первую строку: ")
    s2 = input("Введите вторую строку: ")

    if contains_substring(s1, s2):
        print("Да")
    else:
        print("Нет")



t4()