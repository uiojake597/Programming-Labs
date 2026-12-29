import uuid
from datetime import datetime
import time
import functools
import unittest


class TemperatureError(Exception):
    def __init__(self, value):
        self.value = value
    def __str__(self):
        return f"Некорректная температура: {self.value}"


class RoomOccupationError(Exception):
    def __str__(self):
        return "Операция невозможна: номер свободен или уже занят"


def timer(func):
    """Декоратор: выводит время выполнения метода"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()
        print(f"[timer] {func.__name__} выполнен за {end - start:.6f} сек.")
        return result
    return wrapper


def counter(func):
    """Декоратор: считает количество вызовов метода"""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.count += 1
        print(f"[counter] {func.__name__} вызван {wrapper.count} раз(а)")
        return func(*args, **kwargs)
    wrapper.count = 0
    return wrapper


class Transaction:
    def __init__(self, operation, old_value, new_value, entity_id):
        self.timestamp = datetime.now()
        self.operation = operation
        self.old_value = old_value
        self.new_value = new_value
        self.entity_id = entity_id

    def __str__(self):
        return f"[{self.timestamp.strftime('%H:%M:%S')}] {self.operation}: {self.old_value} → {self.new_value}"


class Room:
    """Гостиничный номер. Ассоциирован с Guest и Thermostat."""
    def __init__(self, room_number: str, max_temp: float = 30.0):
        self.__room_number = room_number
        self.__max_temp = max_temp
        self.__is_occupied = False
        self.__current_guest = None
        self.__id = f"ROOM-{uuid.uuid4().hex[:8].upper()}"
        self.__transactions = []

    @property
    def room_number(self): return self.__room_number
    @property
    def max_temp(self): return self.__max_temp
    @max_temp.setter
    def max_temp(self, value):
        if not isinstance(value, (int, float)) or not (15 <= value <= 35):
            raise TemperatureError(value)
        self.__max_temp = value
    @property
    def is_occupied(self): return self.__is_occupied
    @property
    def current_guest(self): return self.__current_guest
    @property
    def id(self): return self.__id

    def log_transaction(self, operation, old, new):
        self.__transactions.append(Transaction(operation, old, new, self.__id))

    @counter
    @timer
    def check_in(self, guest):
        if self.__is_occupied:
            raise RoomOccupationError()
        old = self.__is_occupied
        self.__is_occupied = True
        self.__current_guest = guest
        self.log_transaction("CHECK_IN", old, True)
        print(f"Гость {guest.name} заселился в номер {self.__room_number}")

    @counter
    @timer
    def check_out(self):
        if not self.__is_occupied:
            raise RoomOccupationError()
        old = self.__is_occupied
        print(f"Гость {self.__current_guest.name} выехал из номера {self.__room_number}")
        self.__current_guest = None
        self.__is_occupied = False
        self.log_transaction("CHECK_OUT", old, False)

    def __str__(self):
        status = "Занят" if self.__is_occupied else "Свободен"
        guest = self.__current_guest.name if self.__current_guest else "—"
        return f"Номер {self.__room_number} | {status} | Гость: {guest}"


class Guest:
    """Гость. Ассоциирован с Room."""
    def __init__(self, name: str, preferred_temp: float = 22.0):
        self.__name = name
        self.__preferred_temp = preferred_temp
        self.__id = f"GUEST-{uuid.uuid4().hex[:8].upper()}"
        self.__transactions = []

    @property
    def name(self): return self.__name
    @property
    def preferred_temp(self): return self.__preferred_temp
    @preferred_temp.setter
    def preferred_temp(self, value):
        if not isinstance(value, (int, float)) or not (16 <= value <= 28):
            raise TemperatureError(value)
        old = self.__preferred_temp
        self.__preferred_temp = value
        self.__transactions.append(Transaction("CHANGE_PREFERRED_TEMP", old, value, self.__id))
        print(f"{self.__name}: t {old}°C → {value}°C")
    @property
    def id(self): return self.__id

    def __str__(self):
        return f"Гость: {self.__name} | Предпочитаемая t: {self.__preferred_temp}°C"


class Thermostat:
    """Базовый термостат. Ассоциирован с Room."""
    def __init__(self, room: Room, eco_temp: float = 18.0):
        self.__room = room
        self.__current_temp = 22.0
        self.__eco_temp = eco_temp
        self.__id = f"THERM-{uuid.uuid4().hex[:8].upper()}"
        self.__transactions = []
        self.__energy_consumed = 0.0

    @property
    def room(self): return self.__room
    @property
    def current_temp(self): return self.__current_temp
    @property
    def eco_temp(self): return self.__eco_temp
    @property
    def energy_consumed(self): return round(self.__energy_consumed, 2)
    @property
    def id(self): return self.__id

    def log_transaction(self, operation, old, new):
        self.__transactions.append(Transaction(operation, old, new, self.__id))

    @counter
    @timer
    def set_temperature(self, temp: float):
        if not isinstance(temp, (int, float)):
            raise TemperatureError(temp)
        old = self.__current_temp
        if self.__room.is_occupied:
            self.__current_temp = min(temp, self.__room.max_temp)
        else:
            self.__current_temp = self.__eco_temp
        self.log_transaction("SET_TEMPERATURE", old, self.__current_temp)
        print(f"[Базовый] t = {self.__current_temp}°C")

    def auto_eco_mode(self):
        old = self.__current_temp
        if not self.__room.is_occupied:
            self.__current_temp = self.__eco_temp
            self.log_transaction("AUTO_ECO_MODE", old, self.__current_temp)
            print(f"[Базовый] Эконом-режим: {self.__eco_temp}°C")

    @timer
    def calculate_energy(self, hours: float = 1.0):
        rate = 0.8 if self.__room.is_occupied else 0.3
        consumed = rate * hours
        self.__energy_consumed += consumed
        return consumed

    def __add__(self, value):
        self.set_temperature(self.current_temp + value)
        return self

    def __sub__(self, value):
        self.set_temperature(self.current_temp - value)
        return self

    def __mul__(self, hours):
        return self.calculate_energy(hours)

    def __truediv__(self, value):
        if value == 0:
            raise ZeroDivisionError("Деление на ноль")
        self.set_temperature(self.current_temp / value)
        return self

    def __str__(self):
        return f"Термостат {self.__id} | t={self.__current_temp}°C | Энергия={self.energy_consumed}"


class SmartThermostat(Thermostat):
    def __init__(self, room: Room, eco_temp: float = 18.0):
        super().__init__(room, eco_temp)
        self.__learning_mode = False
        self._Thermostat__id = f"SMART-{uuid.uuid4().hex[:8].upper()}"

    @property
    def learning_mode(self): return self.__learning_mode

    def set_temperature(self, temp: float):
        if not isinstance(temp, (int, float)):
            raise TemperatureError(temp)
        old = self.current_temp
        if self.room.is_occupied:
            temp = min(temp, 26)
            self._Thermostat__current_temp = temp
        else:
            self._Thermostat__current_temp = self.eco_temp
        self.log_transaction("SET_TEMPERATURE", old, self.current_temp)
        print(f"[Smart] t = {self.current_temp}°C")

    def enable_learning(self):
        self.__learning_mode = True
        print(f"SmartThermostat: режим обучения включён")

    def calculate_energy(self, hours: float = 1.0):
        rate = 0.6 if self.room.is_occupied else 0.25
        if self.__learning_mode:
            rate *= 0.9
        consumed = rate * hours
        self._Thermostat__energy_consumed += consumed
        return consumed


class PremiumThermostat(Thermostat):
    def __init__(self, room: Room, eco_temp: float = 17.0):
        super().__init__(room, eco_temp)
        self.__filter_status = 100
        self._Thermostat__id = f"PREMIUM-{uuid.uuid4().hex[:8].upper()}"

    @property
    def filter_status(self): return self.__filter_status

    def set_temperature(self, temp: float):
        if not isinstance(temp, (int, float)):
            raise TemperatureError(temp)
        old = self.current_temp
        if self.room.is_occupied:
            self._Thermostat__current_temp = min(temp, self.room.max_temp)
        else:
            self._Thermostat__current_temp = self.eco_temp
        self.log_transaction("SET_TEMPERATURE", old, self.current_temp)
        print(f"[Premium] t = {self.current_temp}°C")

    def check_filter(self):
        print(f"Фильтр: {self.__filter_status}%")
        return self.__filter_status

    def calculate_energy(self, hours: float = 1.0):
        rate = 0.45 if self.room.is_occupied else 0.2
        consumed = rate * hours
        self._Thermostat__energy_consumed += consumed
        self.__filter_status = max(0, self.__filter_status - hours * 0.5)
        return consumed


class Service:
    """Сервис. Ассоциирован с Thermostat (использует его)."""
    def __init__(self):
        self.__id = f"SERV-{uuid.uuid4().hex[:8].upper()}"
        self.__records = []

    @property
    def id(self): return self.__id

    @counter
    @timer
    def calculate_and_log(self, thermostat: Thermostat, hours: float = 1.0):
        consumption = thermostat.calculate_energy(hours)
        record = {
            "room": thermostat.room.room_number,
            "type": type(thermostat).__name__,
            "temp": thermostat.current_temp,
            "hours": hours,
            "consumption": round(consumption, 2),
            "total": thermostat.energy_consumed
        }
        self.__records.append(record)
        return consumption

    def show_report(self):
        print("\n=== Отчёт ===")
        for r in self.__records:
            print(f"{r['type']:18} | {r['room']} | {r['temp']}°C | {r['hours']}ч | {r['consumption']} кВт·ч")


class TestDecorators(unittest.TestCase):
    def setUp(self):
        self.room = Room("101")
        self.guest = Guest("Тест")
        self.thermo = Thermostat(self.room)

    def test_counter(self):
        self.room.check_in(self.guest)
        self.room.check_out()
        self.assertGreaterEqual(Room.check_in.count, 1)
        self.assertGreaterEqual(Room.check_out.count, 1)

    def test_timer_and_association(self):
        self.room.check_in(self.guest)
        self.thermo.set_temperature(24)
        self.assertEqual(self.thermo.room, self.room)


if __name__ == "__main__":
    print("=" * 60)
    print("АССОЦИАЦИЯ + ДЕКОРАТОРЫ\n")

    room = Room("101")
    guest = Guest("Анна Смирнова", 23.5)
    thermo = SmartThermostat(room)
    service = Service()

    room.check_in(guest)
    thermo.set_temperature(25)
    thermo.enable_learning()

    service.calculate_and_log(thermo, 4)
    service.calculate_and_log(thermo, 2)
    service.show_report()

    room.check_out()
    thermo.auto_eco_mode()

    print("\n" + "=" * 60)
    unittest.main(argv=[''], exit=False, verbosity=2)