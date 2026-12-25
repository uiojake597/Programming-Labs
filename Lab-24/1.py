import os
import pickle
import time
import functools
import unittest
import uuid
from datetime import datetime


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


class RoomDatabase:
    def __init__(self, filename: str = "hotel_rooms.pkl"):
        self.filename = filename
        self.service = Service()
        self.database = {}
        self._keys = []
        self._index = 0
        try:
            self.open_database()
        except Exception:
            self.save_database()

    def _sync_keys(self):
        self._keys = list(self.database.keys())
        if self._index > len(self._keys):
            self._index = len(self._keys)

    def open_database(self):
        with open(self.filename, "rb") as f:
            data = pickle.load(f)
        if isinstance(data, dict) and "rooms" in data:
            self.database = data["rooms"]
            self.service = data.get("service", Service())
        else:
            self.database = data if isinstance(data, dict) else {}
        self._sync_keys()

    def save_database(self):
        payload = {"rooms": self.database, "service": self.service}
        with open(self.filename, "wb") as f:
            pickle.dump(payload, f)

    def __len__(self):
        return len(self.database)

    def __iter__(self):
        self._sync_keys()
        self._index = 0
        return self

    def __next__(self):
        self._sync_keys()
        if self._index >= len(self._keys):
            raise StopIteration
        key = self._keys[self._index]
        self._index += 1
        return self.database[key]

    def prev(self):
        self._sync_keys()
        if self._index <= 0:
            raise StopIteration
        self._index -= 1
        return self.database[self._keys[self._index]]

    @timer
    @Counter
    def add_room(self, room_number: str, max_temp: float = 30.0, thermo_type: str = "base", eco_temp: float = 18.0):
        room_number = str(room_number).strip()
        if room_number in self.database:
            raise ValueError(f"Номер {room_number} уже существует")
        room = Room(room_number, max_temp=max_temp, service=self.service)
        if thermo_type == "smart":
            SmartThermostat(room, eco_temp=eco_temp, service=self.service)
        elif thermo_type == "premium":
            PremiumThermostat(room, eco_temp=eco_temp, service=self.service)
        else:
            Thermostat(room, eco_temp=eco_temp, service=self.service)
        self.database[room_number] = room
        self._sync_keys()
        self.save_database()
        return room

    def get_room(self, room_number: str):
        return self.database.get(str(room_number).strip())

    @timer
    @Counter
    def check_in_guest(self, room_number: str, guest_name: str, preferred_temp: float = 22.0):
        room = self.get_room(room_number)
        if room is None:
            raise KeyError(f"Номер {room_number} не найден")
        guest = Guest(guest_name, preferred_temp=preferred_temp)
        room.check_in(guest)
        self.save_database()
        return guest

    @timer
    @Counter
    def check_out_guest(self, room_number: str):
        room = self.get_room(room_number)
        if room is None:
            raise KeyError(f"Номер {room_number} не найден")
        room.check_out()
        self.save_database()

    @timer
    @Counter
    def change_temperature(self, room_number: str, new_temp: float):
        room = self.get_room(room_number)
        if room is None:
            raise KeyError(f"Номер {room_number} не найден")
        if room.thermostat is None:
            raise ValueError(f"У номера {room_number} нет термостата")
        if room.is_occupied and room.current_guest is not None:
            room.current_guest.preferred_temp = new_temp
        room.thermostat.set_temperature(new_temp)
        self.save_database()

    @timer
    @Counter
    def calculate_room_energy(self, room_number: str, hours: float = 1.0):
        room = self.get_room(room_number)
        if room is None:
            raise KeyError(f"Номер {room_number} не найден")
        if room.thermostat is None:
            raise ValueError(f"У номера {room_number} нет термостата")
        consumption = self.service.calculate_and_log(room.thermostat, hours=hours)
        self.save_database()
        return consumption

    @timer
    @Counter
    def delete_room(self, room_number: str):
        room_number = str(room_number).strip()
        if room_number not in self.database:
            raise KeyError(f"Номер {room_number} не найден")
        del self.database[room_number]
        self._sync_keys()
        self.save_database()


class HotelTerminal:
    def __init__(self, db=None):
        self.db = db if db is not None else RoomDatabase()

    def print_db(self):
        if not self.db:
            print("База номеров пуста.")
            return
        print("\n=== Номера в базе ===")
        for room in self.db:
            thermo = room.thermostat
            t_info = f"{thermo.current_temp}°C ({type(thermo).__name__})" if thermo else "нет"
            guest_name = room.current_guest.name if room.current_guest else "—"
            status = "Занят" if room.is_occupied else "Свободен"
            print(f"Номер {room.room_number} | {status} | Гость: {guest_name} | Термостат: {t_info}")

    def _add_room_ui(self):
        num = input("Номер комнаты: ").strip()
        max_temp = float(input("Макс. температура (по умолч. 30): ") or 30.0)
        eco_temp = float(input("Эко-температура (по умолч. 18): ") or 18.0)
        t_type = (input("Тип термостата (base / smart / premium): ").strip().lower() or "base")
        self.db.add_room(num, max_temp=max_temp, thermo_type=t_type, eco_temp=eco_temp)
        print("Номер добавлен.")

    def _check_in_ui(self):
        num = input("Номер комнаты: ").strip()
        name = input("Имя гостя: ").strip()
        temp = float(input("Предпочитаемая температура (по умолч. 22): ") or 22.0)
        self.db.check_in_guest(num, name, preferred_temp=temp)

    def _change_temp_ui(self):
        num = input("Номер комнаты: ").strip()
        temp = float(input("Новая температура: "))
        self.db.change_temperature(num, temp)

    def _calc_energy_ui(self):
        num = input("Номер комнаты: ").strip()
        hours = float(input("Количество часов: "))
        value = self.db.calculate_room_energy(num, hours=hours)
        print(f"Потреблено: {value:.2f} кВт·ч")

    def _check_out_ui(self):
        num = input("Номер комнаты: ").strip()
        self.db.check_out_guest(num)

    def _delete_room_ui(self):
        num = input("Номер комнаты для удаления: ").strip()
        self.db.delete_room(num)
        print("Номер удалён.")

    def run(self):
        actions = {
            "1": self.print_db,
            "2": self._add_room_ui,
            "3": self._check_in_ui,
            "4": self._change_temp_ui,
            "5": self._calc_energy_ui,
            "6": self._check_out_ui,
            "7": self._delete_room_ui,
            "8": self.db.service.show_report,
        }
        while True:
            print("\n1. Просмотр номеров")
            print("2. Добавить номер")
            print("3. Заселить гостя")
            print("4. Изменить температуру")
            print("5. Рассчитать энергопотребление")
            print("6. Выселить гостя (эконом-режим)")
            print("7. Удалить номер")
            print("8. Отчёт по энергии")
            print("9. Выход")
            choice = input("Выберите действие: ").strip()
            if choice == "9":
                break
            action = actions.get(choice)
            if action is None:
                print("Неверный пункт меню.")
                continue
            try:
                action()
            except (KeyError, ValueError, TemperatureError, RoomOccupationError) as exc:
                print(f"Ошибка: {exc}")


class TestRoomDatabase(unittest.TestCase):
    def setUp(self):
        self.test_file = "test_hotel_rooms.pkl"
        if os.path.exists(self.test_file):
            os.remove(self.test_file)
        self.db = RoomDatabase(filename=self.test_file)

    def tearDown(self):
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_crud_and_persistence(self):
        self.db.add_room("201", max_temp=28.0, thermo_type="smart")
        self.db.check_in_guest("201", "Пётр Петров", preferred_temp=24.0)
        self.db.change_temperature("201", 25.0)
        reloaded = RoomDatabase(filename=self.test_file)
        room = reloaded.get_room("201")
        self.assertIsNotNone(room)
        self.assertTrue(room.is_occupied)
        self.assertEqual(room.thermostat.current_temp, 25.0)
        reloaded.delete_room("201")
        self.assertIsNone(reloaded.get_room("201"))

    def test_iterator_and_prev(self):
        self.db.add_room("101")
        self.db.add_room("102")
        numbers = [r.room_number for r in self.db]
        self.assertEqual(numbers, ["101", "102"])
        last = self.db.prev()
        self.assertEqual(last.room_number, "102")

    def test_checkout_eco_and_energy(self):
        self.db.add_room("301", thermo_type="base", eco_temp=18.0)
        self.db.check_in_guest("301", "Ольга", preferred_temp=23.0)
        energy_occupied = self.db.calculate_room_energy("301", hours=2)
        self.db.check_out_guest("301")
        room = self.db.get_room("301")
        self.assertFalse(room.is_occupied)
        self.assertEqual(room.thermostat.current_temp, 18.0)
        energy_eco = self.db.calculate_room_energy("301", hours=2)
        self.assertGreater(energy_occupied, energy_eco)


if __name__ == "__main__":
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestRoomDatabase)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    if result.wasSuccessful():
        HotelTerminal().run()