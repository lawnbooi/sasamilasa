from abc import ABC, abstractmethod
import random


class Human:
    def __init__(self, name, level=1):
        self._name = name
        self.level = level
        self.max_hp = 500
        self.hp = self.max_hp
        self.max_mp = 500
        self.mp = self.max_mp
        self.strength = 100
        self.intellect = 100
        self.dexterity = 75
        self.base_crit = 0.05 + self.dexterity * 0.005
        self.active_effects = []

    @property
    def name(self):
        return self._name

    @property
    def is_alive(self):
        return self.hp > 0

    def take_damage(self, damage):
        actual_damage = max(0, damage)
        self.hp = max(0, self.hp - actual_damage)
        print(f"{self._name} получает {actual_damage} урона. Осталось здоровья {self.hp}/{self.max_hp}")
        if not self.is_alive:
            print(f"{self._name} выдохся и умер")

    def basic_damage(self):
        return max(1, int(self.strength + random.randint(0, 3)))

    def attack(self, target):
        if not self.is_alive:
            print(f"{self._name} умер. Атака не производится")
            return
        if not target.is_alive:
            print(f"{target.name} умер. Нельзя производить атаку над мертвыми")
            return

    def add_effect(self, effect):
        print(f"Применяется эффект {effect.name} к {self._name}")
        self.active_effects.append(effect)

    def apply_effects(self):
        for effect in self.active_effects[:]:
            effect.apply(self)
            effect.duration -= 1
            if effect.duration <= 0:
                print(f"Эффект {effect.name} на {self._name} закончился")
                self.active_effects.remove(effect)

    def __str__(self):
        return f"{self._name} [HP: {self.hp}/{self.max_hp} MP: {self.mp}/{self.max_mp}]"


class Character(Human, ABC):
    @abstractmethod
    def basic_attack(self, target):
        pass

    @abstractmethod
    def use_skill(self, other):
        pass

