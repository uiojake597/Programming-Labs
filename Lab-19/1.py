import pickle
import uuid
from datetime import datetime
import unittest
import os


class Transaction:
    def __init__(self, operation: str, old_value, new_value, entity_id: str):
        self.timestamp = datetime.now()
        self.operation = operation
        self.old_value = old_value
        self.new_value = new_value
        self.entity_id = entity_id

    def __str__(self):
        return (f"[{self.timestamp.strftime('%Y-%m-%d %H:%M:%S')}] "
                f"{self.operation} | {self.entity_id} | "
                f"{self.old_value} → {self.new_value}")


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
        old_status = self.is_occupied
        self.is_occupied = True
        self.current_guest = guest
        self.log_transaction("CHECK_IN", old_status, True)
        print(f"Гость {guest.name} заселился в номер {self.room_number}")

    def check_out(self):
        if self.current_guest:
            old_status = self.is_occupied
            print(f"Гость {self.current_guest.name} выехал из номера {self.room_number}")
            self.current_guest = None
            self.is_occupied = False
            self.log_transaction("CHECK_OUT", old_status, False)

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
        old_temp = self.current_temp
        if self.room.is_occupied:
            if temp > self.room.max_temp:
                temp = self.room.max_temp
            self.current_temp = temp
            self.log_transaction("SET_TEMPERATURE", old_temp, self.current_temp)
            print(f"Температура в номере {self.room.room_number} установлена на {self.current_temp}°C")
        else:
            self.current_temp = self.eco_temp
            self.log_transaction("SET_TEMPERATURE", old_temp, self.current_temp)

    def auto_eco_mode(self):
        old_temp = self.current_temp
        if not self.room.is_occupied:
            self.current_temp = self.eco_temp
            self.log_transaction("AUTO_ECO_MODE", old_temp, self.current_temp)
            print(f"Автоматический переход в эконом-режим ({self.eco_temp}°C)")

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
        old_records_count = len(self.records)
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
        self.log_transaction("CALCULATE_ENERGY", old_records_count, len(self.records))
        return consumption

    def show_report(self):
        print("\n=== Отчёт по энергопотреблению ===")
        for r in self.records:
            print(f"Номер {r['room']} | {r['temp']}°C | {r['hours']}ч | "
                  f"{r['consumption']} кВт·ч ({r['mode']})")

    def __str__(self):
        return f"Сервис управления климатом (ID: {self.id}) | Записей: {len(self.records)}"

    def __del__(self):
        print(f"Деструктор: Сервис {self.id} уничтожен")

def save_object(obj, filename: str):
    with open(filename, 'wb') as f:
        pickle.dump(obj, f)
    print(f"Объект {type(obj).__name__} сохранён в {filename}")

def load_object(filename: str):
    with open(filename, 'rb') as f:
        obj = pickle.load(f)
    print(f"Объект загружен из {filename}")
    return obj

class TestHotelSystem(unittest.TestCase):

    def test_destructor(self):
        room = Room("999")
        del room

    def test_transactions(self):
        guest = Guest("Тестовый Гость")
        guest.set_preferred_temp(23.5)
        self.assertEqual(len(guest.transactions), 1)

    def test_serialization(self):
        room = Room("555", max_temp=28.0)
        save_object(room, "room_test.pkl")
        loaded = load_object("room_test.pkl")
        self.assertEqual(loaded.room_number, "555")
        self.assertEqual(loaded.max_temp, 28.0)
        if os.path.exists("room_test.pkl"):
            os.remove("room_test.pkl")


if __name__ == "__main__":

    #unittest.main(argv=['first-arg-is-ignored'], exit=False, verbosity=1)

    print("="*60)
    print("ДЕМОНСТРАЦИЯ РАБОТЫ ПРОГРАММЫ:\n")

    room = Room("101")
    guest = Guest("Иван Иванов", 24.0)
    thermo = Thermostat(room)
    service = Service()

    room.check_in(guest)
    guest.set_preferred_temp(25.0)
    thermo.set_temperature(26.0)

    service.calculate_energy(thermo, 5)

    room.check_out()
    thermo.auto_eco_mode()

    service.calculate_energy(thermo, 8)
    service.show_report()

    save_object(room, "room_final.pkl")
    save_object(thermo, "thermo_final.pkl")

    print("\nПрограмма успешно завершена!")
