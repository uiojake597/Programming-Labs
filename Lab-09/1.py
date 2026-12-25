def unique_letters(word):
    letters = set(word.lower())
    return ''.join(sorted(letters)), len(letters)

word = input()
letters, count = unique_letters(word)
print(letters)
print(count)