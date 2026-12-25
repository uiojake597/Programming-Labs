def con(s):

    return len(s) - len(s.replace("а", ""))

def t7():

    s = input("Введите строку: ")
    c = con(s)
    print(c)

t7()