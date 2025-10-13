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


class Strategy(ABC):
    @abstractmethod
    def execute(self, boss, targets):
        pass


class AggressiveStrategy(Strategy):
    def execute(self, boss, targets):
        alive_targets = [t for t in targets if t.is_alive]
        if not alive_targets:
            return

        target = max(alive_targets, key=lambda c: c.hp)
        damage = boss.strength * 2.5
        print(f"{boss.name} производит жесткую атаку {target.name} на {damage:.1f} урона!")
        target.take_damage(damage)


class DefensiveStrategy(Strategy):
    def execute(self, boss, targets):
        heal_amount = boss.strength * 2
        boss.hp = min(boss.max_hp, boss.hp + heal_amount)
        print(f"{boss.name} производит защиту, восстанавливая {heal_amount} здоровья. HP = {boss.hp}")


class AoeStrategy(Strategy):
    def execute(self, boss, targets):
        alive_targets = [t for t in targets if t.is_alive]
        if not alive_targets:
            return

        damage = boss.strength * 1.8
        print(f"{boss.name} использует массовую атаку на всех врагов!")
        for target in alive_targets:
            target.take_damage(damage)


class DebuffStrategy(Strategy):
    def execute(self, boss, targets):
        alive_targets = [t for t in targets if t.is_alive]
        if not alive_targets:
            return

        target = random.choice(alive_targets)
        effect = PowerEffect("Проклятие слабости", 3, negative=True)
        target.add_effect(effect)
        print(f"{boss.name} насылает проклятие на {target.name}, уменьшая его силу")


class Boss(Character):
    def __init__(self, name, level=15, hp=2000, mp=300, strength=80, intellect=60, dexterity=40):
        super().__init__(name, level)
        self.max_hp = hp
        self.hp = hp
        self.max_mp = mp
        self.mp = mp
        self.strength = strength
        self.intellect = intellect
        self.dexterity = dexterity
        self.base_crit = 0.1 + self.dexterity * 0.003
        self.phase = 1
        self.strategy = AggressiveStrategy()
        self.special_attack_cooldown = 0

    def change_strategy(self, strategy):
        self.strategy = strategy

    def basic_attack(self, target):
        damage = self.strength * 1.5
        crit = random.random() < self.base_crit
        if crit:
            damage *= 2
            print("Критический удар!")
        print(f"{self.name} атакует {target.name} на {damage} урона")
        target.take_damage(damage)

    def use_skill(self, targets):
        if self.hp < self.max_hp * 0.5 and self.phase == 1:
            self.phase = 2
            print("Босс Алекс впадает в ярость! Его атаки становятся сильнее!")
            self.strength *= 1.5

        if self.hp < self.max_hp * 0.25 and self.phase == 2:
            self.phase = 3
            print("БОСС ПЕРЕХОДИТ В ФИНАЛЬНУЮ ФОРМУ!")
            self.strength *= 1.3
            self.max_hp += 500
            self.hp += 500

        alive_targets = [t for t in targets if t.is_alive]
        num_alive = len(alive_targets)

        if self.phase == 1:
            strategies = [AggressiveStrategy(), DefensiveStrategy()]
        elif self.phase == 2:
            strategies = [AggressiveStrategy(), AoeStrategy(), DefensiveStrategy()]
        else:  # phase 3
            strategies = [AggressiveStrategy(), AoeStrategy(), DebuffStrategy()]

        if self.special_attack_cooldown <= 0 or (self.phase >= 2 and random.random() < 0.7):
            chosen_strategy = random.choice(strategies)
            chosen_strategy.execute(self, targets)
            self.special_attack_cooldown = random.randint(2, 4)
        else:
            if alive_targets:
                target = random.choice(alive_targets)
                self.basic_attack(target)
            self.special_attack_cooldown -= 1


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


class Effect:
    def __init__(self, name, duration):
        self.name = name
        self.duration = duration

    def apply(self, target):
        print(f"Накладывается эффект {self.name} на {target.name}")


class RegenEffect(Effect):
    def apply(self, target):
        heal = 15
        target.hp = min(target.max_hp, target.hp + heal)
        print(f" {target.name} исцеляется от эффекта регенерации +{heal} HP")


class PowerEffect(Effect):
    def __init__(self, name, duration, negative=False):
        super().__init__(name, duration)
        self.negative = negative
        self.applied = False

    def apply(self, target):
        if not self.applied:
            if self.negative:
                target.strength = max(10, target.strength - 20)
            else:
                target.strength += 20
            self.applied = True
        super().apply(target)


class SmartEffect(Effect):
    def apply(self, target):
        target.intellect += 15
        print(f" {target.name} становится умнее благодаря эффекту на +15 интеллекта")


class BurnEffect(Effect):
    def apply(self, target):
        burn_damage = target.max_hp * 0.05
        target.take_damage(burn_damage)
        print(f" {target.name} горит и получает {burn_damage} урона!")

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


class Fight:
    def __init__(self, team, boss):
        self.team = team
        self.boss = boss
        self.round = 1

    def start(self):
        print("начало кринжового боя! Добро против Босса темного подземелья Алекса!")

        while self.boss.is_alive and any(h.is_alive for h in self.team):
            print(f"--- Раунд {self.round} ---")
            print(f"{self.boss}")
            for hero in self.team:
                if hero.is_alive:
                    print(f"{hero}")


            for entity in self.team + [self.boss]:
                entity.apply_effects()
            for hero in self.team:
                if not hero.is_alive:
                    continue
                if not self.boss.is_alive:
                    break

                print(f"\nХод {hero.name}:")

                if isinstance(hero, Healer_Dasa):
                    wounded = [h for h in self.team if h.is_alive and h.hp < h.max_hp * 0.4]
                    if wounded and len(wounded) > 1 and hero.mp >= 60:
                        hero.mass_heal(self.team)
                    elif wounded and hero.mp >= 25:
                        hero.use_skill(self.team)
                    else:
                        hero.attack(self.boss)

                elif isinstance(hero, Warrior_Sasa):
                    if hero.rage >= 50 and sum(1 for h in self.team if h.is_alive) > 1:
                        hero.whirlwind_attack([self.boss])
                    else:
                        hero.attack(self.boss)

                elif isinstance(hero, Mage_Milasa):
                    if hero.mp >= 40:
                        hero.fireball(self.boss)
                    else:
                        hero.attack(self.boss)
                    hero.restore_mana()

            if not self.boss.is_alive:
                break

            if self.boss.is_alive:
                print(f"\nХод {self.boss.name}:")
                self.boss.use_skill(self.team)

            self.round += 1
            print("\n" + "=" * 50)
            if self.round > 7:
                print("Бой затянулся... Босс Алекс теряет контроль...")
                self.boss.take_damage(self.boss.max_hp * 0.1)
        print("гейм овер")
        if not self.boss.is_alive:
            print("победа! Герои победили Босса Алекса! ")
            print("красавчики!!!")
            for hero in self.team:
                if hero.is_alive:
                    print(f"{hero.name} выжил в этой кринжовой битве")
        else:
            print("Неудача... в следующий раз повезёт...")


if __name__ == "__main__":
    warrior = Warrior_Sasa("Воин Саса")
    mage = Mage_Milasa("Маг Миласа")
    healer = Healer_Dasa("Хиллер Даса")

    team = [warrior, mage, healer]
    boss = Boss("Босс темного подземелья Алекс")
    battle = Fight(team, boss)
    battle.start()