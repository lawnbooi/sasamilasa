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