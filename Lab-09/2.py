def same_letters(s):
    words = s.split()
    sets = [set(w.lower()) for w in words]
    return sets[0] == sets[1] == sets[2]

print(same_letters(input()))