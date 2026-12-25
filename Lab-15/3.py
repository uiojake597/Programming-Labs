import subprocess
import ipaddress
import platform


def ping_ip(ip):
    param = "-n" if platform.system().lower() == "windows" else "-c"
    try:
        output = subprocess.check_output(["ping", param, "1", str(ip)],
                                         stderr=subprocess.STDOUT, timeout=2)
        return True
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
        return False


def ping_range():
    ip_range = input("Введите диапазон (например 192.168.1.1-192.168.1.20): ")
    try:
        start, end = ip_range.split('-')
        start_ip = ipaddress.ip_address(start.strip())
        end_ip = ipaddress.ip_address(end.strip())

        print("\nПроверяем доступность устройств...")
        alive = []

        current = start_ip
        while current <= end_ip:
            if ping_ip(current):
                print(f"✓ {current} — доступен")
                alive.append(str(current))
            else:
                print(f"✗ {current} — недоступен")
            current += 1

        print(f"\nНайдено доступных IP: {len(alive)}")
        if alive:
            print("Доступные адреса:", ", ".join(alive))

    except Exception as e:
        print("Ошибка:", e)


if __name__ == "__main__":
    ping_range()