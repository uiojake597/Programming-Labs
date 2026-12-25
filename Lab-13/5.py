import argparse


def analyze_file(filename):
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            content = f.read()
    except FileNotFoundError:
        return None, None, None, f'ошибка: файл "{filename}" не найден.'
    except Exception as e:
        return None, None,None, f'ошибка при чтении файла: {e}'


    lines = content.count('/n') + 1 if content else 0
    words = content.split()
    word_count = len(words)
    if word_count == 0:
        return lines, 0, [], None
    avg_length = sum(len(w) for w in words) / word_count
    long_words = [w for w in words if len(w) > avg_length]
    return lines, word_count, long_words, None

def main():
    parser = argparse.ArgumentParser(description='Работа с текстовыми фалами: запись,чтение,анализ.')
    parser.add_argument('text', nargs='?', type=str, help='текст для записи в файл(не используется с флагом -r/--read или -c)')
    parser.add_argument('-f', '--file', type=str, default='Task1_output.txt', help='Имя файла для работы по умолчанию Task1_output.txt')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('-r', '--read', action='store_true', help="прочитать содержимое файла и вынести на экран")
    group.add_argument('-c','--count',action='store_true',help='Подсчитать количество строк и слов,вывести слова длинее средней длины')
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


    elif args.count:
        if args.text is not None:
            print(f'Ошибка: при использовании -с текст указывать нельзя.')
            return
        lines, words, long_words, error = analyze_file(args.file)
        if error:
            print(error)
            return
        print(f'Файл "{args.file}": строк ={lines}, слов = {words}')
        if long_words:
            print('Слова длинее средней длины:')
            for w in long_words:
                print(f' {w} (длина {len(w)}')
        else:
            print('Нет слов длинее средней длины.')
    else:
        if args.text is None:
            print('Ошибка: необходимо указать текст для записи(или используйте -r/--read для чтения).')
            return
        if not args.text.strip():
            print('ошибка: передан пустой текст.')
            return
        try:
            with open(args.file, 'w', encoding='utf-8') as f:
                f.write(args.text)
            print(f'Текст усмпешно записан в файл "{args.file}"')
        except Exception as e:
            print(f'Ошибка при записи в файл: {e}')

if __name__ == '__main__':
    main()

