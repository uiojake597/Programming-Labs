M = int(input("номер месяца: "))
D = int(input("номер дня: "))
bad = True # булевая переменная
if M < 1 or M > 12:
    bad = False
else:
    if M == 1 or M == 3 or M == 5 or M == 7 or M == 8 or M == 10 or M == 12:
        if D < 1 or D > 31:
            bad = False
        elif M == 4 or M == 6 or M == 9 or M == 11:
            if D < 1 or D > 30:
                bad = False
        elif M == 2:
            if D < 1 or D > 28:
                bad = False
if not bad: #if bad == False
    print(-1)
else:
    days = D
    if M > 1:
        days += 31
    if M > 2:
        days += 28
    if M > 3:
        days += 31
    if M > 4:
        days += 30
    if M > 5:
        days += 31
    if M > 6:
        days += 30
    if M > 7:
        days += 31
    if M > 8:
        days += 31
    if M > 9:
        days += 30
    if M > 10:
        days += 31
    if M > 11:
        days += 30
    gone= 365 - days
    print(f"До Нового года осталось: {gone} дней")

