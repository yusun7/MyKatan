import json
from os.path import exists

class UserData:
    def __init__(self, data_location: str):
        self.data_location = data_location
        self.name:str = None
        self.load_data()

    def load_data(self):
        if exists(self.data_location):
            with open(self.data_location, "r", encoding="utf-8") as f:
                data = json.load(f)
                self.name = data["name"]
        else:
            self.set_name("Anonymous")

    def set_name(self, name: str):
        self.name = name
        self.dump_data()

    def dump_data(self):
        data = {"name": self.name}

        with open(self.data_location, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False)