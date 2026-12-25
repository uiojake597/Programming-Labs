import re

def words_start_with_vowel(text):
    # Гласные: аеёиоуыэюя + АЕЁИОУЫЭЮЯ
    return re.findall(r'\b[аеёиоуыэюяАЕЁИОУЫЭЮЯ]\w*', text)

s = input()
print(words_start_with_vowel(s))