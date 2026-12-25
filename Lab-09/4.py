def analyze_text(text):
    words = text.split()
    freq = {}
    for w in words:
        freq[w] = freq.get(w, 0) + 1

    unique_count = len(freq)
    max_len = max(len(w) for w in freq)
    longest = sorted(w for w in freq if len(w) == max_len)

    max_freq = max(freq.values())
    most_freq = sorted(w for w, c in freq.items() if c == max_freq)

    min_freq = min(freq.values())
    rarest = sorted(w for w, c in freq.items() if c == min_freq)

    sorted_by_freq = sorted(freq.items(), key=lambda x: (-x[1], x[0]))

    return unique_count, longest, most_freq, rarest, sorted_by_freq

# Демонстрация
text = input()  # или многострочный ввод
uc, long, freq, rare, ordered = analyze_text(text)

print("Количество различных слов:", uc)
print("Самое длинное слово:", *long)
print("Самое частотное слово:", *freq)
print("Самое редкое слово:", *rare)
print("Все слова по убыванию частоты:")
for w, c in ordered:
    print(w, c)