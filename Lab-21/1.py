import uuid
from datetime import datetime
import unittest


class TemperatureError(Exception):
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return f"Некорректная температура: {self.value}"


class RoomOccupationError(Exception):
    def __str__(self):
        return "Операция невозможна: номер свободен или уже занят"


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
    def room_number(self):
        return self.__room_number

    @property
    def max_temp(self):
        return self.__max_temp

    @max_temp.setter
    def max_temp(self, value):
        if not isinstance(value, (int, float)) or value < 15 or value > 35:
            raise TemperatureError(value)
        self.__max_temp = value

    @property
    def is_occupied(self):
        return self.__is_occupied

    @property
    def current_guest(self):
        return self.__current_guest

    @property
    def id(self):
        return self.__id

    def log_transaction(self, operation, old, new):
        self.__transactions.append(Transaction(operation, old, new, self.__id))

    def check_in(self, guest):
        if self.__is_occupied:
            raise RoomOccupationError()
        old = self.__is_occupied
        self.__is_occupied = True
        self.__current_guest = guest
        self.log_transaction("CHECK_IN", old, True)
        print(f"Гость {guest.name} заселился в номер {self.__room_number}")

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
        return f"Номер {self.__room_number} | {status} | Гость: {guest} | Макс. t: {self.__max_temp}°C"


class Guest:
    def __init__(self, name: str, preferred_temp: float = 22.0):
        self.__name = name
        self.__preferred_temp = preferred_temp
        self.__id = f"GUEST-{uuid.uuid4().hex[:8].upper()}"
        self.__transactions = []

    @property
    def name(self):
        return self.__name

    @property
    def preferred_temp(self):
        return self.__preferred_temp

    @preferred_temp.setter
    def preferred_temp(self, value):
        if not isinstance(value, (int, float)) or not (16 <= value <= 28):
            raise TemperatureError(value)
        old = self.__preferred_temp
        self.__preferred_temp = value
        self.__transactions.append(Transaction("CHANGE_PREFERRED_TEMP", old, value, self.__id))
        print(f"{self.__name}: предпочитаемая температура {old}°C → {value}°C")

    @property
    def id(self):
        return self.__id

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
    def room(self):
        return self.__room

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

    def log_transaction(self, operation, old, new):
        self.__transactions.append(Transaction(operation, old, new, self.__id))

    def set_temperature(self, temp: float):
        if not isinstance(temp, (int, float)):
            raise TemperatureError(temp)
        old = self.__current_temp
        if self.__room.is_occupied:
            self.__current_temp = min(temp, self.__room.max_temp)
        else:
            self.__current_temp = self.__eco_temp
        self.log_transaction("SET_TEMPERATURE", old, self.__current_temp)
        print(f"[Базовый] Температура в номере {self.__room.room_number}: {self.__current_temp}°C")

    def auto_eco_mode(self):
        old = self.__current_temp
        if not self.__room.is_occupied:
            self.__current_temp = self.__eco_temp
            self.log_transaction("AUTO_ECO_MODE", old, self.__current_temp)
            print(f"[Базовый] Эконом-режим: {self.__eco_temp}°C")

    def calculate_energy(self, hours: float = 1.0):
        rate = 0.8 if self.__room.is_occupied else 0.3
        consumed = rate * hours
        self.__energy_consumed += consumed
        return consumed

    def __str__(self):
        return f"Термостат {self.__id} | Номер {self.__room.room_number} | t={self.__current_temp}°C | Энергия={self.energy_consumed} кВт·ч"


class SmartThermostat(Thermostat):
    def __init__(self, room: Room, eco_temp: float = 18.0, humidity_control: bool = True):
        super().__init__(room, eco_temp)
        self.__humidity_control = humidity_control
        self.__learning_mode = False
        self._Thermostat__id = f"SMART-{uuid.uuid4().hex[:8].upper()}"

    @property
    def humidity_control(self):
        return self.__humidity_control

    @property
    def learning_mode(self):
        return self.__learning_mode

    def set_temperature(self, temp: float):
        if not isinstance(temp, (int, float)):
            raise TemperatureError(temp)
        old = self.current_temp
        if self.room.is_occupied:
            if temp > 26:
                temp = 26
                print("SmartThermostat: температура ограничена 26°C")
            self._Thermostat__current_temp = temp
        else:
            self._Thermostat__current_temp = self.eco_temp
        self.log_transaction("SET_TEMPERATURE", old, self.current_temp)
        print(f"[Smart] Температура: {self.current_temp}°C")

    def enable_learning(self):
        self.__learning_mode = True
        print(f"SmartThermostat {self.id}: режим обучения включён")

    def calculate_energy(self, hours: float = 1.0):
        rate = 0.6 if self.room.is_occupied else 0.25
        if self.__learning_mode:
            rate *= 0.9
        consumed = rate * hours
        self._Thermostat__energy_consumed += consumed
        return consumed


class PremiumThermostat(Thermostat):
    def __init__(self, room: Room, eco_temp: float = 17.0, voice_control: bool = True):
        super().__init__(room, eco_temp)
        self.__voice_control = voice_control
        self.__filter_status = 100
        self._Thermostat__id = f"PREMIUM-{uuid.uuid4().hex[:8].upper()}"

    @property
    def voice_control(self):
        return self.__voice_control

    @property
    def filter_status(self):
        return self.__filter_status

    def set_temperature(self, temp: float):
        if not isinstance(temp, (int, float)):
            raise TemperatureError(temp)
        old = self.current_temp
        if self.room.is_occupied:
            self._Thermostat__current_temp = min(temp, self.room.max_temp)
            print(f"[Premium + Voice] Установлена температура {self.current_temp}°C")
        else:
            self._Thermostat__current_temp = self.eco_temp
            print(f"[Premium] Номер свободен → {self.eco_temp}°C")
        self.log_transaction("SET_TEMPERATURE", old, self.current_temp)

    def check_filter(self):
        if self.__filter_status < 30:
            print(f"PremiumThermostat: ВНИМАНИЕ! Фильтр загрязнён ({self.__filter_status}%)")
        else:
            print(f"PremiumThermostat: Фильтр в порядке ({self.__filter_status}%)")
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
    def id(self):
        return self.__id

    def calculate_and_log(self, thermostat: Thermostat, hours: float = 1.0):
        consumption = thermostat.calculate_energy(hours)
        record = {
            "room": thermostat.room.room_number,
            "type": type(thermostat).__name__,
            "temp": thermostat.current_temp,
            "hours": hours,
            "consumption": round(consumption, 2),
            "total_energy": thermostat.energy_consumed
        }
        self.__records.append(record)
        return consumption

    def show_report(self):
        print("\n=== Отчёт по энергопотреблению ===")
        for r in self.__records:
            print(f"{r['type']:20} | Номер {r['room']} | {r['temp']}°C | "
                  f"{r['hours']}ч | {r['consumption']} кВт·ч | Всего: {r['total_energy']}")


class TestEncapsulation(unittest.TestCase):
    def setUp(self):
        self.room = Room("101")
        self.guest = Guest("Иван Иванов", 24.0)

    def test_private_attributes(self):
        self.assertTrue(hasattr(self.room, "_Room__room_number"))
        self.assertTrue(hasattr(self.guest, "_Guest__name"))

    def test_temperature_error(self):
        with self.assertRaises(TemperatureError):
            self.guest.preferred_temp = 40
        with self.assertRaises(TemperatureError):
            self.room.max_temp = 50

    def test_occupation_error(self):
        self.room.check_in(self.guest)
        with self.assertRaises(RoomOccupationError):
            self.room.check_in(self.guest)
        self.room.check_out()
        with self.assertRaises(RoomOccupationError):
            self.room.check_out()

    def test_properties(self):
        self.assertEqual(self.guest.name, "Иван Иванов")
        self.guest.preferred_temp = 23.5
        self.assertEqual(self.guest.preferred_temp, 23.5)


if __name__ == "__main__":
    print("=" * 60)
    print("ДЕМОНСТРАЦИЯ (Инкапсуляция + Исключения)\n")

    room1 = Room("101")
    room2 = Room("205", max_temp=28)
    guest = Guest("Анна Смирнова", 23.5)

    thermo_smart = SmartThermostat(room1)
    thermo_premium = PremiumThermostat(room2)
    service = Service()

    try:
        room1.check_in(guest)
        thermo_smart.set_temperature(27)
        thermo_smart.enable_learning()

        room2.check_in(guest)
        thermo_premium.set_temperature(24)
        thermo_premium.check_filter()

        service.calculate_and_log(thermo_smart, 5)
        service.calculate_and_log(thermo_premium, 5)

        room1.check_out()
        thermo_smart.auto_eco_mode()
        service.calculate_and_log(thermo_smart, 8)
        service.show_report()

        print("\n--- Демонстрация исключений ---")
        guest.preferred_temp = 35

    except (TemperatureError, RoomOccupationError) as e:
        print(f"Поймано исключение: {e}")

    print("\n" + "=" * 60)
    print("Запуск unit-тестов...\n")
    unittest.main(argv=[''], exit=False, verbosity=2)