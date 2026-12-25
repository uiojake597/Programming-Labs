from unittest.util import three_way_cmp


class Guest:
    def __init__(self, name: str, preferred_temp: float = 22.0):
        self.name = name
        self.preferred_temp = preferred_temp

    def get_name(self):
        return self.name

    def get_preferred_temp(self):
        return self.preferred_temp

    def set_preferred_temp(self, temp: float):
        if 10 <= temp <= 30:
            self.preferred_temp = temp
            print(f"Предпочитаемая температура для {self.name} изменена на {temp}°C")
        else:
            print("Ошибка: Температура должна быть от 10 до 30°C")


class Thermostat:
    def __init__(self, room_number: int):
        self.room_number = room_number
        self.current_temp = 20.0
        self.target_temp = 22.0
        self.mode = "comfort"
        self.energy_consumed = 0.0

    def get_current_temp(self):
        return round(self.current_temp, 1)

    def get_target_temp(self):
        return self.target_temp

    def get_mode(self):
        return self.mode

    def get_energy_consumed(self):
        return round(self.energy_consumed, 2)

    def set_target_temp(self, temp: float):
        if 10 <= temp <= 30:
            self.target_temp = temp
            print(f"В номере {self.room_number} установлена температура {temp}°C")
        else:
            print("Ошибка: Температура должна быть от 10 до 30°C")

    def switch_to_economy(self):
        if self.mode != "economy":
            self.mode = "economy"
            self.target_temp = 18.0
            print(f"Номер {self.room_number}: Автоматический переход в эконом-режим (18°C)")

    def update_energy(self, hours: float = 1.0):
        rate = 0.8 if self.mode == "comfort" else 0.3
        self.energy_consumed += rate * hours

        if abs(self.current_temp - self.target_temp) > 0.5:
            if self.current_temp < self.target_temp:
                self.current_temp += 1.0
            else:
                self.current_temp -= 1.0


class Room:
    def __init__(self, room_number: int):
        self.room_number = room_number
        self.thermostat = Thermostat(room_number)
        self.guest = None
        self.is_occupied = False

    def check_in(self, guest: Guest):
        self.guest = guest
        self.is_occupied = True
        self.thermostat.set_target_temp(guest.get_preferred_temp())
        print(f"Гость {guest.get_name()} заселился в номер {self.room_number}")

    def check_out(self):
        if self.guest is not None:
            print(f"Гость {self.guest.get_name()} выехал из номера {self.room_number}")
            self.thermostat.switch_to_economy()
            self.guest = None
            self.is_occupied = False


class HotelService:
    def __init__(self):
        self.rooms = {}

    def add_room(self, room_number: int):
        self.rooms[room_number] = Room(room_number)

    def get_room(self, room_number: int):
        return self.rooms.get(room_number)



if __name__ == "__main__":
    print("=== Система управления климатом в отеле ===\n")

    service = HotelService()
    service.add_room(101)

    guest = Guest("Иван Иванов", 24.0)
    room = service.get_room(101)


    print("1. Заселение гостя:")
    room.check_in(guest)

    print("\n2. Начальное состояние:")
    thermo = room.thermostat
    print(f"   Текущая температура: {thermo.get_current_temp()}°C")
    print(f"   Целевая температура: {thermo.get_target_temp()}°C")
    print(f"   Режим: {thermo.get_mode()}")


    print("\n3. Прошло 3 часа:")
    for i in range(3):
        thermo.update_energy(1)
        print(f"   После {i+1} часа: {thermo.get_current_temp()}°C | "
              f"Энергия: {thermo.get_energy_consumed()} кВт·ч")


    print("\n4. Выезд гостя:")
    room.check_out()

    print("\n5. Состояние после выезда:")
    print(f"   Текущая темупература: {thermo.get_current_temp()}°C" )
    print(f"   Целевая температура: {thermo.get_target_temp()}°C")
    print(f"   Режим: {thermo.get_mode()}")
    print(f"   Энергии всего: {thermo.get_energy_consumed()} кВт.ч")
    print("\n   Программа выполнена")