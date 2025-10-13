from abc import ABC, abstractmethod
import random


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


class PowerEffect:
    pass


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
