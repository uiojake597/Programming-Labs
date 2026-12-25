import requests
import json


def get_users_info():
    url = "https://jsonplaceholder.typicode.com/users"
    response = requests.get(url)
    users = response.json()

    for user in users:
        name = user["name"]
        city = user["address"]["city"]
        phone = user["phone"]
        print(f"Имя: {name}")
        print(f"Город: {city}")
        print(f"Телефон: {phone}")
        print("-" * 40)


get_users_info()