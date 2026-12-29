import uuid
from datetime import datetime
import time
import functools
import pickle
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
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()
        print(f"[timer] {func.__name__} выполнен за {end - start:.6f} сек.")
        return result
    return wrapper


def counter(func):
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
        print("SmartThermostat: режим обучения включён")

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


class Hotel:
    """
    Контейнер-агрегатор.
    Хранит номера и связанные с ними термостаты.
    Поддерживает итерацию.
    """
    def __init__(self, filename="hotel.pkl"):
        self.filename = filename
        self.rooms = {}          # room_number -> Room
        self.thermostats = {}    # room_number -> Thermostat
        self._index = 0
        self._keys = []

        try:
            self.load()
        except:
            self.save()

    def add_room(self, room_number: str, thermostat_type="standard", max_temp=30.0):
        if room_number in self.rooms:
            print(f"Номер {room_number} уже существует")
            return

        room = Room(room_number, max_temp)
        self.rooms[room_number] = room

        if thermostat_type == "smart":
            thermo = SmartThermostat(room)
        elif thermostat_type == "premium":
            thermo = PremiumThermostat(room)
        else:
            thermo = Thermostat(room)

        self.thermostats[room_number] = thermo
        self._keys = list(self.rooms.keys())
        print(f"Добавлен номер {room_number} с термостатом {type(thermo).__name__}")

    def get_room(self, room_number: str):
        return self.rooms.get(room_number)

    def get_thermostat(self, room_number: str):
        return self.thermostats.get(room_number)

    def __iter__(self):
        self._index = 0
        self._keys = list(self.rooms.keys())
        return self

    def __next__(self):
        if self._index >= len(self._keys):
            raise StopIteration
        key = self._keys[self._index]
        self._index += 1
        return self.rooms[key]

    def __len__(self):
        return len(self.rooms)

    def save(self):
        data = {
            "rooms": self.rooms,
            "thermostats": self.thermostats
        }
        with open(self.filename, "wb") as f:
            pickle.dump(data, f)
        print(f"Данные сохранены в {self.filename}")

    def load(self):
        with open(self.filename, "rb") as f:
            data = pickle.load(f)
        self.rooms = data["rooms"]
        self.thermostats = data["thermostats"]
        self._keys = list(self.rooms.keys())
        print(f"Данные загружены из {self.filename}")

    def __str__(self):
        return f"Отель: {len(self.rooms)} номеров"


class TestHotelContainer(unittest.TestCase):
    def setUp(self):
        self.hotel = Hotel("test_hotel.pkl")
        self.hotel.rooms.clear()
        self.hotel.thermostats.clear()

    def test_add_and_iter(self):
        self.hotel.add_room("101", "smart")
        self.hotel.add_room("102", "premium")
        self.hotel.add_room("103")

        self.assertEqual(len(self.hotel), 3)

        numbers = []
        for room in self.hotel:
            numbers.append(room.room_number)

        self.assertIn("101", numbers)
        self.assertIn("102", numbers)
        self.assertIn("103", numbers)

    def test_get_objects(self):
        self.hotel.add_room("201", "smart")
        room = self.hotel.get_room("201")
        thermo = self.hotel.get_thermostat("201")

        self.assertIsNotNone(room)
        self.assertIsInstance(thermo, SmartThermostat)
        self.assertEqual(thermo.room, room)


if __name__ == "__main__":
    print("=" * 60)
    print("АГРЕГАЦИЯ + КОНТЕЙНЕР + ИТЕРАТОР\n")

    hotel = Hotel()

    hotel.add_room("101", "smart")
    hotel.add_room("205", "premium")
    hotel.add_room("310")

    guest1 = Guest("Анна Смирнова", 23.5)
    guest2 = Guest("Иван Петров", 21.0)

    room101 = hotel.get_room("101")
    thermo101 = hotel.get_thermostat("101")

    room101.check_in(guest1)
    thermo101.set_temperature(24)
    thermo101.enable_learning()

    print("\n--- Перебор номеров через итератор ---")
    for room in hotel:
        print(room)

    print(f"\nВсего номеров в отеле: {len(hotel)}")

    hotel.save()

    print("\n" + "=" * 60)
    unittest.main(argv=[''], exit=False, verbosity=2)