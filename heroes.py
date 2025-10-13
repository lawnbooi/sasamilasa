from abc import ABC, abstractmethod
import random
class Warrior_Sasa(Human):
    def __init__(self, name, **kwargs):
        super().__init__(name, **kwargs)
        self.strength += 40
        self.max_hp += 200
        self.hp = self.max_hp
        self.rage = 0

    def attack(self, target):
        if not self.is_alive or not target.is_alive:
            return {"атакующий": self._name, "цель": target.name, "урон": 0, "крит": False}

        base = self.basic_damage() + 10
        crit = random.random() < self.base_crit
        dmg = int(base * (2.0 if crit else 1.0))

        # Накопление ярости
        self.rage = min(100, self.rage + 10)

        target.take_damage(dmg)
        print(f" {self._name} атакует {target.name} на {dmg} урона" + (" крит!" if crit else ""))
        return {"атакующий": self._name, "цель": target.name, "урон": dmg, "крит": crit}

    def whirlwind_attack(self, targets):
        if self.rage < 50:
            print(f"Недостаточно ярости для атаки торнадо!")
            return False

        self.rage -= 50
        alive_targets = [t for t in targets if t.is_alive]
        damage = self.strength * 1.2

        print(f"{self._name} использует атаку торнадо!")
        for target in alive_targets:
            target.take_damage(damage)
        return True


class Mage_Milasa(Human):
    def __init__(self, name, **kwargs):
        super().__init__(name, **kwargs)
        self.intellect += 50
        self.max_mp += 100
        self.mp = self.max_mp

    def fireball(self, target):
        cost = 40
        if self.mp < cost:
            print(f"{self._name} не хватает маны на огненный шар")
            return False

        self.mp -= cost
        base_dmg = 80 + self.intellect * 0.8
        crit = random.random() < self.base_crit

        if crit:
            base_dmg *= 2
            print(f"крит! {self._name} запускает ОГРОМЕННЫЙ огненный шар в {target.name}!")
        else:
            print(f"{self._name} атакует {target.name} огненным шаром!")

        target.take_damage(int(base_dmg))

        if random.random() < 0.3:
            target.add_effect(BurnEffect("Горение", 2))

        return True

    def attack(self, target):
        if not self.is_alive or not target.is_alive:
            return {"атакующий": self._name, "цель": target.name, "урон": 0, "крит": False}

        dmg = max(1, int(self.intellect * 0.3 + random.randint(5, 15)))
        crit = random.random() < self.base_crit
        if crit:
            dmg = int(dmg * 1.5)

        target.take_damage(dmg)
        print(f" {self._name} атакует {target.name} магией на {dmg} урона")
        return {"атакующий": self._name, "цель": target.name, "урон": dmg, "крит": crit}

    def restore_mana(self):
        restore_amount = self.intellect * 0.1
        self.mp = min(self.max_mp, self.mp + restore_amount)
        print(f"{self._name} восстанавливает ману: {self.mp}/{self.max_mp}")


class Healer_Dasa(Human):
    def __init__(self, name, **kwargs):
        super().__init__(name, **kwargs)
        self.intellect += 30
        self.max_mp += 150
        self.mp = self.max_mp

    def attack(self, target):
        if not self.is_alive or not target.is_alive:
            return {"атакующий": self._name, "цель": target.name, "урон": 0, "крит": False}

        dmg = max(1, int(self.intellect * 0.2))
        target.take_damage(dmg)
        print(f" {self._name} атакует {target.name} святой магией на {dmg} урона")
        return {"атакующий": self._name, "цель": target.name, "урон": dmg, "крит": False}

    def use_skill(self, team):
        possible_targets = [c for c in team if c.is_alive and c.hp < c.max_hp]
        if not possible_targets:
            print(f" {self._name}: Все здоровы, исцеление не требуется")
            return False

        if self.mp < 25:
            print(f"{self._name}: Недостаточно маны для исцеления")
            return False

        target = min(possible_targets, key=lambda c: c.hp / c.max_hp)
        heal = random.randint(self.intellect * 1, self.intellect * 2)

        print(f"{self._name} исцеляет {target.name} на {heal} здоровья")
        target.hp = min(target.hp + heal, target.max_hp)
        self.mp -= 25
        return True

    def mass_heal(self, team):
        if self.mp < 60:
            print(f"{self._name}: Недостаточно маны для массового исцеления")
            return False
        heal_amount = self.intellect * 1.5
        print(f"{self._name} использует Массовое исцеление!")
        for member in team:
            if member.is_alive:
                member.hp = min(member.hp + heal_amount, member.max_hp)
                print(f"   {member.name} получает {heal_amount} здоровья")
        self.mp -= 60
        return True
