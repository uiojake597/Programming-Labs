import argparse
def main():
    parser = argparse.ArgumentParser(description='Запись текста в файл или чтнение файла.')
    parser.add_argument('text', nargs='?', type=str, help='текст для записи в файл(не используется с флагом -r/--read)')
    parser.add_argument('-f', '--file', type=str, default='Task1_output.txt')
    parser.add_argument('-r', '--read', action='store_true', help="прочитать содержимое файла и вынести на экран")

    args = parser.parse_args()

    if  args.read:
        if args.text is not None:
            print('Ошибка при использовании флага -r/--read текст указывать нельзя')
            return
        try:
            with open(args.file, 'r', encoding='utf-8') as f:
                content = f.read()
            print(f'содержимое файла "{args.file}":\n{content}')
        except FileNotFoundError:
            print(f'Ошибка: файл "{args.file}" не найден.')
        except Exception as e:
            print(f'Ошибка при чтнение файла: {e}')

    else:
        if args.text is None:
            print('Ошибка: необходимо указать текст для записи(или используйте -r/--read для чтения).')
            return
        if not args.text.strip():
            print('ошибка: передан пустой текст.')
            return
        try:
            with open(args.file, 'w', encoding = 'utf-8') as f:
                f.write(args.text)
            print(f'Текст усмпешно записан в файл "{args.file}"')
        except Exception as e:
            print(f'Ошибка при записи в файл: {e}')

if __name__ == '__main__':
    main()
