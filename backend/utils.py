import os

from flask import json
FILE_PATH = "users.txt"


def read_users_from_file():
    if not os.path.exists(FILE_PATH):
        return {"users": []}

    with open(FILE_PATH, "r") as file:
        return json.load(file)


def write_users_to_file(user):
    data = read_users_from_file()

    data["users"].append(user)

    with open(FILE_PATH, "w") as file:
        json.dump(data, file, indent=4)