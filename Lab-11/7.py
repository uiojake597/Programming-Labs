def sum_numbers_in_file(input_filename, output_filename):
    with open(input_filename, 'r', encoding='utf-8') as fin, \
            open(output_filename, 'w', encoding='utf-8') as fout:
        for line in fin:
            numbers = [int(x) for x in line.split() if x.lstrip('-').isdigit()]
            total = sum(numbers)
            fout.write(str(total) + '\n')


with open('input7.txt', 'w', encoding='utf-8') as f:
    f.write("10 20 30\n")
    f.write("5 15\n")
    f.write("-3 7 0 12\n")

sum_numbers_in_file('input7.txt', 'output7.txt')

with open('output7.txt', 'r', encoding='utf-8') as f:
    print(f.read())