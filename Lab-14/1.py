import argparse
def main():
    parser = argparse.ArgumentParser(description='Запись текста в Task1_output.txt')
    parser.add_argument('text', type=str, help='Текст для записи в файл')
    args = parser.parse_args()

    with open('Task1_output.txt', 'w', encoding='utf-8') as file:
        file.write(args.text)

    print(f'Текст успешно записан в файл Task1_output.txt')

if __name__ == '__main__':
    main()