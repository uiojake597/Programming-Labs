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
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        end = time.perf_counter()
        print(f"[timer] {func.__qualname__} выполнен за {end - start:.6f} сек.")
        return result

    return wrapper


class Counter:
    registry = {}

    def __init__(self, func):
        self.func = func
        self.count = 0
        Counter.registry[func.__qualname__] = self
        functools.update_wrapper(self, func)

    def __call__(self, *args, **kwargs):
        self.count += 1
        print(f"[counter] {self.__qualname__} вызван {self.count} раз(а)")
        return self.func(*args, **kwargs)

    def __get__(self, instance, owner):
        if instance is None:
            return self
        bound = self.func.__get__(instance, owner)
        counter_ref = self

        @functools.wraps(bound)
        def wrapper(*args, **kwargs):
            counter_ref.count += 1
            print(f"[counter] {self.__qualname__} вызван {counter_ref.count} раз(а)")
            return bound(*args, **kwargs)

        wrapper.count = property(lambda _: counter_ref.count)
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


class Guest:
    def __init__(self, name: str, preferred_temp: float = 22.0):
        self.__name = name
        self.__preferred_temp = preferred_temp
        self.__id = f"GUEST-{uuid.uuid4().hex[:8].upper()}"
        self.__transactions = []
        self.__rooms = []

    @property
    def name(self):
        return self.__name

    @property
    def preferred_temp(self):
        return self.__preferred_temp

    @preferred_temp.setter
    @timer
    @Counter
    def preferred_temp(self, value):
        if not isinstance(value, (int, float)) or not (16 <= value <= 28):
            raise TemperatureError(value)
        old = self.__preferred_temp
        self.__preferred_temp = value
        self.__transactions.append(Transaction("CHANGE_PREFERRED_TEMP", old, value, self.__id))
        print(f"{self.__name}: t {old}°C → {value}°C")
        for room in self.__rooms:
            if room.current_guest is self and room.thermostat is not None:
                room.thermostat.set_temperature(value)

    @property
    def id(self):
        return self.__id

    @property
    def rooms(self):
        return tuple(self.__rooms)

    def link_room(self, room):
        if room not in self.__rooms:
            self.__rooms.append(room)

    def unlink_room(self, room):
        if room in self.__rooms:
            self.__rooms.remove(room)

    def __str__(self):
        return f"Гость: {self.__name} | Предпочитаемая t: {self.__preferred_temp}°C"


class Room:
    def __init__(self, room_number: str, max_temp: float = 30.0, service=None):
        self.__room_number = room_number
        self.__max_temp = max_temp
        self.__is_occupied = False
        self.__current_guest = None
        self.__thermostat = None
        self.__service = None
        self.__id = f"ROOM-{uuid.uuid4().hex[:8].upper()}"
        self.__transactions = []
        if service is not None:
            service.register_room(self)

    @property
    def room_number(self):
        return self.__room_number

    @property
    def max_temp(self):
        return self.__max_temp

    @max_temp.setter
    def max_temp(self, value):
        if not isinstance(value, (int, float)) or not (15 <= value <= 35):
            raise TemperatureError(value)
        self.__max_temp = value

    @property
    def is_occupied(self):
        return self.__is_occupied

    @property
    def current_guest(self):
        return self.__current_guest

    @property
    def thermostat(self):
        return self.__thermostat

    @property
    def service(self):
        return self.__service

    @property
    def id(self):
        return self.__id

    def attach_thermostat(self, thermostat):
        self.__thermostat = thermostat

    def attach_service(self, service):
        self.__service = service

    def log_transaction(self, operation, old, new):
        self.__transactions.append(Transaction(operation, old, new, self.__id))

    @timer
    @Counter
    def check_in(self, guest: Guest):
        if self.__is_occupied:
            raise RoomOccupationError()
        old = self.__is_occupied
        self.__is_occupied = True
        self.__current_guest = guest
        guest.link_room(self)
        self.log_transaction("CHECK_IN", old, True)
        print(f"Гость {guest.name} заселился в номер {self.__room_number}")
        if self.__thermostat is not None:
            self.__thermostat.set_temperature(guest.preferred_temp)

    @timer
    @Counter
    def check_out(self):
        if not self.__is_occupied:
            raise RoomOccupationError()
        old = self.__is_occupied
        guest = self.__current_guest
        print(f"Гость {guest.name} выехал из номера {self.__room_number}")
        self.__current_guest = None
        self.__is_occupied = False
        guest.unlink_room(self)
        self.log_transaction("CHECK_OUT", old, False)
        if self.__thermostat is not None:
            self.__thermostat.auto_eco_mode()

    def __str__(self):
        status = "Занят" if self.__is_occupied else "Свободен"
        guest = self.__current_guest.name if self.__current_guest else "—"
        return f"Номер {self.__room_number} | {status} | Гость: {guest}"


class Thermostat:
    def __init__(self, room: Room, eco_temp: float = 18.0, service=None):
        self.__room = room
        self.__service = None
        self.__current_temp = 22.0
        self.__eco_temp = eco_temp
        self.__id = f"THERM-{uuid.uuid4().hex[:8].upper()}"
        self.__transactions = []
        self.__energy_consumed = 0.0
        room.attach_thermostat(self)
        if service is not None:
            service.attach_thermostat(self)

    @property
    def room(self):
        return self.__room

    @property
    def service(self):
        return self.__service

    @property
    def current_temp(self):
        return self.__current_temp

    @property
    def eco_temp(self):
        return self.__eco_temp

    @property
    def energy_consumed(self):
        return round(self.__energy_consumed, 2)

    @property
    def id(self):
        return self.__id

    def attach_service(self, service):
        self.__service = service

    def log_transaction(self, operation, old, new):
        self.__transactions.append(Transaction(operation, old, new, self.__id))

    @timer
    @Counter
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

    @timer
    @Counter
    def auto_eco_mode(self):
        old = self.__current_temp
        if not self.__room.is_occupied:
            self.__current_temp = self.__eco_temp
            self.log_transaction("AUTO_ECO_MODE", old, self.__current_temp)
            print(f"[Базовый] Эконом-режим: {self.__eco_temp}°C")

    @timer
    @Counter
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
    def __init__(self, room: Room, eco_temp: float = 18.0, service=None):
        super().__init__(room, eco_temp, service=service)
        self.__learning_mode = False
        self._Thermostat__id = f"SMART-{uuid.uuid4().hex[:8].upper()}"

    @property
    def learning_mode(self):
        return self.__learning_mode

    @timer
    @Counter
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

    @timer
    @Counter
    def enable_learning(self):
        self.__learning_mode = True
        print("SmartThermostat: режим обучения включён")

    @timer
    @Counter
    def calculate_energy(self, hours: float = 1.0):
        rate = 0.6 if self.room.is_occupied else 0.25
        if self.__learning_mode:
            rate *= 0.9
        consumed = rate * hours
        self._Thermostat__energy_consumed += consumed
        return consumed


class PremiumThermostat(Thermostat):
    def __init__(self, room: Room, eco_temp: float = 17.0, service=None):
        super().__init__(room, eco_temp, service=service)
        self.__filter_status = 100
        self._Thermostat__id = f"PREMIUM-{uuid.uuid4().hex[:8].upper()}"

    @property
    def filter_status(self):
        return self.__filter_status

    @timer
    @Counter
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

    @timer
    @Counter
    def check_filter(self):
        print(f"Фильтр: {self.__filter_status}%")
        return self.__filter_status

    @timer
    @Counter
    def calculate_energy(self, hours: float = 1.0):
        rate = 0.45 if self.room.is_occupied else 0.2
        consumed = rate * hours
        self._Thermostat__energy_consumed += consumed
        self.__filter_status = max(0, self.__filter_status - hours * 0.5)
        return consumed


class Service:
    def __init__(self):
        self.__id = f"SERV-{uuid.uuid4().hex[:8].upper()}"
        self.__rooms = {}
        self.__thermostats = []
        self.__records = []

    @property
    def id(self):
        return self.__id

    @property
    def rooms(self):
        return dict(self.__rooms)

    @property
    def thermostats(self):
        return tuple(self.__thermostats)

    @timer
    @Counter
    def register_room(self, room: Room):
        self.__rooms[room.room_number] = room
        room.attach_service(self)
        if room.thermostat is not None:
            self.attach_thermostat(room.thermostat)

    @timer
    @Counter
    def attach_thermostat(self, thermostat: Thermostat):
        if thermostat not in self.__thermostats:
            self.__thermostats.append(thermostat)
        thermostat.attach_service(self)
        if thermostat.room.room_number not in self.__rooms:
            self.__rooms[thermostat.room.room_number] = thermostat.room
            thermostat.room.attach_service(self)

    @timer
    @Counter
    def calculate_and_log(self, thermostat: Thermostat, hours: float = 1.0):
        self.attach_thermostat(thermostat)
        consumption = thermostat.calculate_energy(hours)
        record = {
            "room": thermostat.room.room_number,
            "type": type(thermostat).__name__,
            "temp": thermostat.current_temp,
            "hours": hours,
            "consumption": round(consumption, 2),
            "total": thermostat.energy_consumed,
        }
        self.__records.append(record)
        return consumption

    @timer
    @Counter
    def show_report(self):
        print("\n=== Отчёт ===")
        for r in self.__records:
            print(f"{r['type']:18} | {r['room']} | {r['temp']}°C | {r['hours']}ч | {r['consumption']} кВт·ч")


class TestDecoratorsAndAssociations(unittest.TestCase):
    def setUp(self):
        self.service = Service()
        self.room = Room("101", service=self.service)
        self.guest = Guest("Тест")
        self.thermo = Thermostat(self.room, service=self.service)

    def test_counter(self):
        before = Counter.registry["Room.check_in"].count
        self.room.check_in(self.guest)
        self.room.check_out()
        self.assertEqual(Counter.registry["Room.check_in"].count, before + 1)

    def test_associations(self):
        self.room.check_in(self.guest)
        self.assertEqual(self.thermo.room, self.room)
        self.assertEqual(self.room.thermostat, self.thermo)
        self.assertEqual(self.room.service, self.service)
        self.assertEqual(self.thermo.service, self.service)
        self.assertIn(self.room, self.guest.rooms)

    def test_auto_eco_on_checkout(self):
        self.room.check_in(self.guest)
        self.thermo.set_temperature(25)
        self.room.check_out()
        self.assertEqual(self.thermo.current_temp, self.thermo.eco_temp)


if __name__ == "__main__":
    print("=" * 60)
    print("АССОЦИАЦИЯ + ДЕКОРАТОРЫ\n")

    service = Service()
    room = Room("101", service=service)
    guest = Guest("Анна Смирнова", 23.5)
    thermo = SmartThermostat(room, service=service)

    room.check_in(guest)
    guest.preferred_temp = 25.0
    thermo.enable_learning()

    service.calculate_and_log(thermo, 4)
    service.calculate_and_log(thermo, 2)
    service.show_report()

    room.check_out()

    print("\n=== Статистика вызовов ===")
    for name, c in Counter.registry.items():
        print(f"{name}: {c.count}")

    print("\n" + "=" * 60)
    unittest.main(argv=[""], exit=False, verbosity=2)