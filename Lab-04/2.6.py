K = int(input("количество грибов K: "))

if K < 0:
    print("Мы не находили грибы, а только теряли")
else:
    last = K % 10
    if 11 <= last <= 19:
        ending = "грибов"
    elif last == 1:
        end = "гриб"
    elif 2 <= last <= 4:
        end = "гриба"
    else:
        end = "грибов"

    print(f"Мы нашли в лесу {K} {end}")