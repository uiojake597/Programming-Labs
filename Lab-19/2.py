import uuid
import pickle
from datetime import datetime
import os


class Transaction:
    def __init__(self, operation: str, old_value, new_value, entity_id: str):
        self.timestamp = datetime.now()
        self.operation = operation
        self.old_value = old_value
        self.new_value = new_value
        self.entity_id = entity_id

    def __str__(self):
        return (f"[{self.timestamp.strftime('%H:%M:%S')}] "
                f"{self.operation}: {self.old_value} → {self.new_value}")


class Room:
    def __init__(self, room_number: str, max_temp: float = 30.0):
        self.room_number = room_number
        self.max_temp = max_temp
        self.is_occupied = False
        self.current_guest = None
        self.id = self.generate_id()
        self.transactions = []

    def generate_id(self):
        return f"ROOM-{uuid.uuid4().hex[:8].upper()}"

    def log_transaction(self, operation: str, old, new):
        self.transactions.append(Transaction(operation, old, new, self.id))

    def check_in(self, guest):
        old = self.is_occupied
        self.is_occupied = True
        self.current_guest = guest
        self.log_transaction("CHECK_IN", old, True)
        print(f"Гость {guest.name} заселился в номер {self.room_number}")

    def check_out(self):
        if self.current_guest:
            old = self.is_occupied
            print(f"Гость {self.current_guest.name} выехал из номера {self.room_number}")
            self.current_guest = None
            self.is_occupied = False
            self.log_transaction("CHECK_OUT", old, False)

    def show_transactions(self):
        print(f"\n--- История транзакций для Номера {self.room_number} ({self.id}) ---")
        for t in self.transactions:
            print(t)

    def __str__(self):
        status = "Занят" if self.is_occupied else "Свободен"
        guest = self.current_guest.name if self.current_guest else "—"
        return (f"Номер {self.room_number} (ID: {self.id})\n"
                f"Статус: {status}\n"
                f"Текущий гость: {guest}\n"
                f"Макс. температура: {self.max_temp}°C")

    def __del__(self):
        print(f"Деструктор: Номер {self.room_number} ({self.id}) уничтожен")


class Guest:
    def __init__(self, name: str, preferred_temp: float = 22.0):
        self.name = name
        self.preferred_temp = preferred_temp
        self.id = self.generate_id()
        self.transactions = []

    def generate_id(self):
        return f"GUEST-{uuid.uuid4().hex[:8].upper()}"

    def log_transaction(self, operation: str, old, new):
        self.transactions.append(Transaction(operation, old, new, self.id))

    def set_preferred_temp(self, new_temp: float):
        old = self.preferred_temp
        self.preferred_temp = new_temp
        self.log_transaction("CHANGE_PREFERRED_TEMP", old, new_temp)
        print(f"Гость {self.name} изменил предпочитаемую температуру: {old}°C → {new_temp}°C")

    def show_transactions(self):
        print(f"\n--- История транзакций для Гостя {self.name} ({self.id}) ---")
        for t in self.transactions:
            print(t)

    def __str__(self):
        return (f"Гость: {self.name} (ID: {self.id})\n"
                f"Предпочитаемая температура: {self.preferred_temp}°C")

    def __del__(self):
        print(f"Деструктор: Гость {self.name} ({self.id}) уничтожен")


class Thermostat:
    def __init__(self, room: Room, eco_temp: float = 18.0):
        self.room = room
        self.current_temp = 22.0
        self.eco_temp = eco_temp
        self.id = self.generate_id()
        self.transactions = []

    def generate_id(self):
        return f"THERM-{uuid.uuid4().hex[:8].upper()}"

    def log_transaction(self, operation: str, old, new):
        self.transactions.append(Transaction(operation, old, new, self.id))

    def set_temperature(self, temp: float):
        old = self.current_temp
        if self.room.is_occupied:
            if temp > self.room.max_temp:
                temp = self.room.max_temp
            self.current_temp = temp
        else:
            self.current_temp = self.eco_temp
        self.log_transaction("SET_TEMPERATURE", old, self.current_temp)
        print(f"Температура в номере {self.room.room_number} установлена на {self.current_temp}°C")

    def auto_eco_mode(self):
        old = self.current_temp
        if not self.room.is_occupied:
            self.current_temp = self.eco_temp
            self.log_transaction("AUTO_ECO_MODE", old, self.current_temp)
            print(f"Автоматический переход в эконом-режим ({self.eco_temp}°C)")

    def show_transactions(self):
        print(f"\n--- История транзакций для Термостата {self.id} ---")
        for t in self.transactions:
            print(t)

    def __str__(self):
        return (f"Термостат (ID: {self.id})\n"
                f"Номер: {self.room.room_number}\n"
                f"Текущая температура: {self.current_temp}°C\n"
                f"Эко-температура: {self.eco_temp}°C")

    def __del__(self):
        print(f"Деструктор: Термостат {self.id} уничтожен")


class Service:
    def __init__(self):
        self.id = self.generate_id()
        self.records = []
        self.transactions = []

    def generate_id(self):
        return f"SERV-{uuid.uuid4().hex[:8].upper()}"

    def log_transaction(self, operation: str, old, new):
        self.transactions.append(Transaction(operation, old, new, self.id))

    def calculate_energy(self, thermostat: Thermostat, hours: float = 1.0):
        old_count = len(self.records)
        if not thermostat.room.is_occupied:
            consumption = hours * 0.5
            mode = "Эконом"
        else:
            consumption = hours * (thermostat.current_temp - 15) * 0.1
            mode = "Комфорт"

        record = {
            "room": thermostat.room.room_number,
            "temp": thermostat.current_temp,
            "hours": hours,
            "consumption": round(consumption, 2),
            "mode": mode,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M")
        }
        self.records.append(record)
        self.log_transaction("CALCULATE_ENERGY", old_count, len(self.records))
        return consumption

    def show_report(self):
        print("\n=== Отчёт по энергопотреблению ===")
        for r in self.records:
            print(f"Номер {r['room']} | {r['temp']}°C | {r['hours']}ч | "
                  f"{r['consumption']} кВт·ч ({r['mode']})")

    def show_transactions(self):
        print(f"\n--- История транзакций для Сервиса {self.id} ---")
        for t in self.transactions:
            print(t)

    def __str__(self):
        return f"Сервис управления климатом (ID: {self.id}) | Записей: {len(self.records)}"

    def __del__(self):
        print(f"Деструктор: Сервис {self.id} уничтожен")


def save_object(obj, filename: str):
    with open(filename, 'wb') as f:
        pickle.dump(obj, f)
    print(f"Объект {type(obj).__name__} сохранён в {filename}")


if __name__ == "__main__":

    room = Room("101")
    guest = Guest("Иван Иванов", 24.0)
    thermo = Thermostat(room)
    service = Service()

    print("=" * 60)
    print("ДЕМОНСТРАЦИЯ РАБОТЫ СИСТЕМЫ:\n")

    room.check_in(guest)
    guest.set_preferred_temp(25.0)
    thermo.set_temperature(25.0)

    service.calculate_energy(thermo, 5)

    room.check_out()
    thermo.auto_eco_mode()

    service.calculate_energy(thermo, 8)
    service.show_report()

    room.show_transactions()
    guest.show_transactions()
    thermo.show_transactions()
    service.show_transactions()

    save_object(room, "room_final.pkl")
    save_object(thermo, "thermo_final.pkl")

    print("\n" + "=" * 60)
    print("Программа успешно завершена!")