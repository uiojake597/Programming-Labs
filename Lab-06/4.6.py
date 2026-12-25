def format_name(full_name):

    parts = full_name.split()
    if len(parts) == 3:
        surname = parts[0].title()
        name = parts[1][0].upper() + "."
        patronymic = parts[2][0].upper() + "."
        return f"{surname} {name}{patronymic}"
    return "Неверный формат"

def t6():

    full_name = input("Введите фамилию, имя, отчество: ")
    result = format_name(full_name)
    print(result)


t6()