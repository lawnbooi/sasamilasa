class Item:
    def __init__(self, name, effect=None):
        self.name = name
        self.effect = effect
    def use(self, target):
        print (f"{target.name} применяет предмет {self.name}")

class Inventory :
    def __init__(self):
        self.items = []
    def add_item(self, item):
        self.items.append(item)
    def use_item(self, idx, target):
        if 0<=idx<len(self.items):
            self.items[idx].use(target)
