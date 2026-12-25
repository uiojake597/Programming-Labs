import argparse
def main():
    parser = argparse.ArgumentParser(description='Запись текста в файл. Можно указать имя файла (по дефолту Task1_output.txt).')
    parser.add_argument('text', type=str, help='Текст для записи в файл')
    parser.add_argument('-f','--file', type=str, default='Task1_output.txt', help='Имя файла для записи(по умолчанию: Task1_output.txt)')
    args = parser.parse_args()

    if not args.text.strip():
        print('Ошибка: передан пустой текст.')
        return
    try:
        with open(args.file, 'w', encoding='utf-8') as f:
            f.write(args.text)
        print(f'Текст успешно записан в файл "{args.file}"')
    except Exception as e:
        print(f'Ошибка при запси в файл : {e}')

if __name__ == '__main__':
    main()