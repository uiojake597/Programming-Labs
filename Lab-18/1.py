import uuid
from datetime import datetime


class Room:
    def __init__(self, room_number: str, max_temp: float = 30.0):
        self.room_number = room_number
        self.max_temp = max_temp
        self.is_occupied = False
        self.current_guest = None
        self.id = self.generate_id()

    def generate_id(self):
        return f"ROOM-{uuid.uuid4().hex[:8].upper()}"

    def check_in(self, guest):
        self.is_occupied = True
        self.current_guest = guest
        print(f"Гость {guest.name} заселился в номер {self.room_number}")

    def check_out(self):
        if self.current_guest:
            print(f"Гость {self.current_guest.name} выехал из номера {self.room_number}")
            self.current_guest = None
            self.is_occupied = False

    def __str__(self):
        status = "Занят" if self.is_occupied else "Свободен"
        guest = self.current_guest.name if self.current_guest else "—"
        return (f"Номер {self.room_number} (ID: {self.id})\n"
                f"Статус: {status}\n"
                f"Текущий гость: {guest}\n"
                f"Макс. температура: {self.max_temp}°C")


class Guest:
    def __init__(self, name: str, preferred_temp: float = 22.0):
        self.name = name
        self.preferred_temp = preferred_temp
        self.id = self.generate_id()

    def generate_id(self):
        return f"GUEST-{uuid.uuid4().hex[:8].upper()}"

    def __str__(self):
        return (f"Гость: {self.name} (ID: {self.id})\n"
                f"Предпочитаемая температура: {self.preferred_temp}°C")


class Thermostat:
    def __init__(self, room: Room, eco_temp: float = 18.0):
        self.room = room
        self.current_temp = 22.0
        self.eco_temp = eco_temp
        self.id = self.generate_id()

    def generate_id(self):
        return f"THERM-{uuid.uuid4().hex[:8].upper()}"

    def set_temperature(self, temp: float):
        if self.room.is_occupied:
            if temp > self.room.max_temp:
                temp = self.room.max_temp
            self.current_temp = temp
            print(f"Температура в номере {self.room.room_number} установлена на {self.current_temp}°C")
        else:
            self.current_temp = self.eco_temp
            print(f"Номер свободен → Эконом-режим: {self.current_temp}°C")

    def auto_eco_mode(self):
        if not self.room.is_occupied:
            self.current_temp = self.eco_temp
            print(f"Автоматический переход в эконом-режим ({self.eco_temp}°C)")

    def __str__(self):
        return (f"Термостат (ID: {self.id})\n"
                f"Номер: {self.room.room_number}\n"
                f"Текущая температура: {self.current_temp}°C\n"
                f"Эко-температура: {self.eco_temp}°C")


class Service:
    def __init__(self):
        self.id = self.generate_id()
        self.records = []

    def generate_id(self):
        return f"SERV-{uuid.uuid4().hex[:8].upper()}"

    def calculate_energy(self, thermostat: Thermostat, hours: float = 1.0):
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
        return consumption

    def show_report(self):
        print("\n=== Отчёт по энергопотреблению ===")
        for r in self.records:
            print(f"Номер {r['room']} | {r['temp']}°C | {r['hours']}ч | "
                  f"{r['consumption']} кВт·ч ({r['mode']})")

    def __str__(self):
        return f"Сервис управления климатом (ID: {self.id}) | Записей: {len(self.records)}"


if __name__ == "__main__":

    print("1. Тестирование конструкторов:")
    room = Room("101")
    guest = Guest("Иван Иванов")
    thermo = Thermostat(room)
    service = Service()

    print(room)
    print(guest)
    print(thermo)
    print(service)

    print("\n2. Основной сценарий:")
    room.check_in(guest)
    thermo.set_temperature(24.5)

    service.calculate_energy(thermo, 5)

    room.check_out()
    thermo.auto_eco_mode()
    service.calculate_energy(thermo, 8)

    service.show_report()

    print("\n Программа выполнена!")