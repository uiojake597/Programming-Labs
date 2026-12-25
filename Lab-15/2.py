import os
import subprocess
import platform

def list_processes():
    try:
        if platform.system() == "Windows":
            output = subprocess.check_output("tasklist", shell=True).decode('cp866', errors='ignore')
        else:
            output = subprocess.check_output(["ps", "aux"]).decode()
        print(output)
    except Exception as e:
        print("Ошибка:", e)

def start_process():
    cmd = input("Введите команду для запуска: ")
    try:
        if platform.system() == "Windows":
            subprocess.Popen(cmd, shell=True)
        else:
            subprocess.Popen(cmd.split())
        print("Процесс запущен.")
    except Exception as e:
        print("Ошибка запуска:", e)

def kill_process():
    if platform.system() == "Windows":
        pid = input("Введите PID процесса: ")
        try:
            subprocess.call(f"taskkill /PID {pid} /F", shell=True)
            print(f"Процесс {pid} завершён.")
        except:
            print("Ошибка завершения.")
    else:
        pid = input("Введите PID: ")
        try:
            os.kill(int(pid), 9)
            print(f"Процесс {pid} завершён.")
        except Exception as e:
            print("Ошибка:", e)

def task_manager():
    while True:
        print("\n=== Диспетчер задач ===")
        print("1. Показать текущие процессы")
        print("2. Запустить новый процесс")
        print("3. Завершить процесс")
        print("0. Выход")
        choice = input("Выберите действие: ")

        if choice == '1': list_processes()
        elif choice == '2': start_process()
        elif choice == '3': kill_process()
        elif choice == '0': break
        else: print("Неверный выбор")

if __name__ == "__main__":
    task_manager()