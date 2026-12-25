def compare_files(file1, file2):
    with open(file1, 'r', encoding='utf-8') as f1, \
            open(file2, 'r', encoding='utf-8') as f2:

        for i, (line1, line2) in enumerate(zip(f1, f2), start=1):
            if line1 != line2:
                return i
        if f1.readline() or f2.readline():
            return i + 1
        return 0


with open('file_a.txt', 'w', encoding='utf-8') as f:
    f.write("строка 1\nстрока 2\nстрока 3\n")

with open('file_b.txt', 'w', encoding='utf-8') as f:
    f.write("строка 1\nстрока X\nстрока 3\n")

print(compare_files('file_a.txt', 'file_b.txt'))  # → 2