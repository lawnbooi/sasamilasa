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
