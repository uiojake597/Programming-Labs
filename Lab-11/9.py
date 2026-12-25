import re
from collections import Counter


def word_frequency(filename):
    with open(filename, 'r', encoding='utf-8') as f:
        text = f.read().lower()

    text = re.sub(r'[^а-яё\s]', ' ', text)

    words = text.split()
    freq = dict(sorted(Counter(words).items()))
    return freq


with open('test.txt', 'w', encoding='utf-8') as f:
    f.write("Мама мыла раму. Раму мыла мама! А папа читал книгу.")

freq = word_frequency('test.txt')
for word, count in freq.items():
    print(f"{word}: {count}")