import uuid
import pickle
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
        return f"[{self.timestamp.strftime('%H:%M:%S')}] {self.operation}: {self.old_value} → {self.new_value}"


class Room:
    def __init__(self, room_number: str, max_temp: float = 30.0):
        self.room_number = room_number
        self.max_temp = max_temp
        self.is_occupied = False
        self.current_guest = None
        self.id = f"ROOM-{uuid.uuid4().hex[:8].upper()}"
        self.transactions = []

    def log_transaction(self, operation, old, new):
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

    def __str__(self):
        status = "Занят" if self.is_occupied else "Свободен"
        guest = self.current_guest.name if self.current_guest else "—"
        return f"Номер {self.room_number} (ID: {self.id}) | {status} | Гость: {guest} | Макс. t: {self.max_temp}°C"


class Guest:
    def __init__(self, name: str, preferred_temp: float = 22.0):
        self.name = name
        self.preferred_temp = preferred_temp
        self.id = f"GUEST-{uuid.uuid4().hex[:8].upper()}"
        self.transactions = []

    def set_preferred_temp(self, new_temp: float):
        old = self.preferred_temp
        self.preferred_temp = new_temp
        self.transactions.append(Transaction("CHANGE_PREFERRED_TEMP", old, new_temp, self.id))
        print(f"{self.name}: предпочитаемая температура {old}°C → {new_temp}°C")

    def __str__(self):
        return f"Гость: {self.name} | Предпочитаемая t: {self.preferred_temp}°C"


class Thermostat:
    def __init__(self, room: Room, eco_temp: float = 18.0):
        self.room = room
        self.current_temp = 22.0
        self.eco_temp = eco_temp
        self.id = f"THERM-{uuid.uuid4().hex[:8].upper()}"
        self.transactions = []
        self.energy_consumed = 0.0

    def log_transaction(self, operation, old, new):
        self.transactions.append(Transaction(operation, old, new, self.id))

    def set_temperature(self, temp: float):
        old = self.current_temp
        if self.room.is_occupied:
            self.current_temp = min(temp, self.room.max_temp)
        else:
            self.current_temp = self.eco_temp
        self.log_transaction("SET_TEMPERATURE", old, self.current_temp)
        print(f"[Базовый] Температура в номере {self.room.room_number}: {self.current_temp}°C")

    def auto_eco_mode(self):
        old = self.current_temp
        if not self.room.is_occupied:
            self.current_temp = self.eco_temp
            self.log_transaction("AUTO_ECO_MODE", old, self.current_temp)
            print(f"[Базовый] Эконом-режим: {self.eco_temp}°C")

    def calculate_energy(self, hours: float = 1.0):
        rate = 0.8 if self.room.is_occupied else 0.3
        consumed = rate * hours
        self.energy_consumed += consumed
        return consumed

    def __str__(self):
        return f"Термостат {self.id} | Номер {self.room.room_number} | t={self.current_temp}°C | Энергия={self.energy_consumed:.2f} кВт·ч"


class SmartThermostat(Thermostat):
    def __init__(self, room: Room, eco_temp: float = 18.0, humidity_control: bool = True):
        super().__init__(room, eco_temp)
        self.humidity_control = humidity_control
        self.learning_mode = False
        self.id = f"SMART-{uuid.uuid4().hex[:8].upper()}"

    def set_temperature(self, temp: float):
        old = self.current_temp
        if self.room.is_occupied:
            if temp > 26:
                temp = 26
                print("SmartThermostat: температура ограничена 26°C")
            self.current_temp = temp
        else:
            self.current_temp = self.eco_temp
        self.log_transaction("SET_TEMPERATURE", old, self.current_temp)
        print(f"[Smart] Температура: {self.current_temp}°C")

    def enable_learning(self):
        self.learning_mode = True
        print(f"SmartThermostat {self.id}: режим обучения включён")

    def calculate_energy(self, hours: float = 1.0):
        rate = 0.6 if self.room.is_occupied else 0.25
        if self.learning_mode:
            rate *= 0.9
        consumed = rate * hours
        self.energy_consumed += consumed
        return consumed


class PremiumThermostat(Thermostat):
    def __init__(self, room: Room, eco_temp: float = 17.0, voice_control: bool = True):
        super().__init__(room, eco_temp)
        self.voice_control = voice_control
        self.filter_status = 100
        self.id = f"PREMIUM-{uuid.uuid4().hex[:8].upper()}"

    def set_temperature(self, temp: float):
        old = self.current_temp
        if self.room.is_occupied:
            self.current_temp = min(temp, self.room.max_temp)
            print(f"[Premium + Voice] Установлена температура {self.current_temp}°C")
        else:
            self.current_temp = self.eco_temp
            print(f"[Premium] Номер свободен → {self.eco_temp}°C")
        self.log_transaction("SET_TEMPERATURE", old, self.current_temp)

    def check_filter(self):
        if self.filter_status < 30:
            print(f"PremiumThermostat: ВНИМАНИЕ! Фильтр загрязнён ({self.filter_status}%)")
        else:
            print(f"PremiumThermostat: Фильтр в порядке ({self.filter_status}%)")
        return self.filter_status

    def calculate_energy(self, hours: float = 1.0):
        rate = 0.45 if self.room.is_occupied else 0.2
        consumed = rate * hours
        self.energy_consumed += consumed
        self.filter_status = max(0, self.filter_status - hours * 0.5)
        return consumed


class Service:
    def __init__(self):
        self.id = f"SERV-{uuid.uuid4().hex[:8].upper()}"
        self.records = []

    def calculate_and_log(self, thermostat: Thermostat, hours: float = 1.0):
        consumption = thermostat.calculate_energy(hours)
        record = {
            "room": thermostat.room.room_number,
            "type": type(thermostat).__name__,
            "temp": thermostat.current_temp,
            "hours": hours,
            "consumption": round(consumption, 2),
            "total_energy": round(thermostat.energy_consumed, 2)
        }
        self.records.append(record)
        return consumption

    def show_report(self):
        print("\n=== Отчёт по энергопотреблению ===")
        for r in self.records:
            print(f"{r['type']:20} | Номер {r['room']} | {r['temp']}°C | "
                  f"{r['hours']}ч | {r['consumption']} кВт·ч | Всего: {r['total_energy']}")


class TestInheritanceAndPolymorphism(unittest.TestCase):
    def setUp(self):
        self.room = Room("101")
        self.guest = Guest("Иван Иванов", 24.0)

    def test_create_descendants(self):
        smart = SmartThermostat(self.room)
        premium = PremiumThermostat(self.room)
        self.assertIsInstance(smart, Thermostat)
        self.assertIsInstance(premium, Thermostat)
        self.assertTrue(hasattr(smart, "humidity_control"))
        self.assertTrue(hasattr(premium, "voice_control"))

    def test_new_methods(self):
        smart = SmartThermostat(self.room)
        premium = PremiumThermostat(self.room)
        smart.enable_learning()
        self.assertTrue(smart.learning_mode)
        self.assertEqual(premium.check_filter(), 100)

    def test_polymorphism_set_temperature(self):
        self.room.check_in(self.guest)
        base = Thermostat(self.room)
        smart = SmartThermostat(self.room)
        premium = PremiumThermostat(self.room)

        base.set_temperature(28)
        smart.set_temperature(28)
        premium.set_temperature(28)

        self.assertEqual(base.current_temp, 28)
        self.assertEqual(smart.current_temp, 26)
        self.assertEqual(premium.current_temp, 28)

    def test_polymorphism_energy(self):
        self.room.check_in(self.guest)
        base = Thermostat(self.room)
        smart = SmartThermostat(self.room)
        premium = PremiumThermostat(self.room)

        e1 = base.calculate_energy(10)
        e2 = smart.calculate_energy(10)
        e3 = premium.calculate_energy(10)

        self.assertGreater(e1, e2)
        self.assertGreater(e2, e3)


if __name__ == "__main__":
    print("=" * 60)
    print("ДЕМОНСТРАЦИЯ СИСТЕМЫ УПРАВЛЕНИЯ КЛИМАТОМ\n")

    room1 = Room("101")
    room2 = Room("205", max_temp=28)
    guest = Guest("Анна Смирнова", 23.5)

    thermo_base = Thermostat(room1)
    thermo_smart = SmartThermostat(room1)
    thermo_premium = PremiumThermostat(room2)

    service = Service()

    room1.check_in(guest)
    thermo_smart.set_temperature(27)
    thermo_smart.enable_learning()

    room2.check_in(guest)
    thermo_premium.set_temperature(24)
    thermo_premium.check_filter()

    service.calculate_and_log(thermo_base, 5)
    service.calculate_and_log(thermo_smart, 5)
    service.calculate_and_log(thermo_premium, 5)

    room1.check_out()
    thermo_smart.auto_eco_mode()

    service.calculate_and_log(thermo_smart, 8)
    service.show_report()

    print("\n" + "=" * 60)
    print("Запуск unit-тестов...\n")
    unittest.main(argv=[''], exit=False, verbosity=2)