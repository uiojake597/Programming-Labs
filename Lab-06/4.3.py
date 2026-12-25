def is_palindrome(s):

    cleaned = s.replace(" ", "").lower()

    return cleaned == cleaned[::-1]

def t3():

    s = input("Введите строку: ")
    if is_palindrome(s):
        print("Да")
    else:
        print("Нет")


t3()