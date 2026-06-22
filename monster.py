from enum import IntEnum

class Monster:
    def __init__(self, name, health, attack):
        self.name = name
        self.health = health
        self.attack = attack

class Team:
    def __init__(self, label, monsters):
        self.label = label
        self.monsters = monsters
        self.activeIdx = 0

    def getActive(self):
        if self.activeIdx < len(self.monsters):
            return self.monsters[self.activeIdx]
        return None

    def advanceAndNextLabel(self):
        self.activeIdx = self.activeIdx + 1
        if self.activeIdx < len(self.monsters):
            return self.label + ":" + self.monsters[self.activeIdx].name
        return "NONE"

    def hasAlive(self):
        return self.activeIdx < len(self.monsters)


class Solution:
    def simulateBattle(self, teamA: Team, teamB: Team):
        events = []

        def attack(attackerTeam: Team, defenderTeam: Team) -> bool:
            attacker = attackerTeam.getActive()
            defender = defenderTeam.getActive()

            damage = attacker.attack
            before_health = defender.health
            after_health = max(before_health - damage, 0)
            defender.health = after_health

            events.append(
                f"[ATTACK] {attackerTeam.label}:{attacker.name} -> "
                f"{defenderTeam.label}:{defender.name} | "
                f"DMG={damage} | HP:{before_health} -> {after_health}"
            )

            if defender.health == 0:
                next_label = defenderTeam.advanceAndNextLabel()
                events.append(
                    f"[DEATH] {defenderTeam.label}:{defender.name} defeated | NEXT={next_label}"
                )
                return True

            return False

        while teamA.hasAlive() and teamB.hasAlive():
            defender_died = attack(teamA, teamB)

            if defender_died:
                continue

            attack(teamB, teamA)

        winner = teamA.label if teamA.hasAlive() else teamB.label
        events.append(f"[RESULT] WINNER={winner}")

        return events

def test1():
    print("===== Test 1 =====")

    solution = Solution()
    monster1 = Monster("Dragon", 10, 5)
    monster2 = Monster("Goblin", 12, 3)
    teamA = Team("A", [monster1])
    teamB = Team("B", [monster2])

    log = solution.simulateBattle(teamA, teamB)
    print(log)
    # Expected:
    # [
    #   "[ATTACK] A:Dragon -> B:Goblin | DMG=5 | HP:12 -> 7",
    #   "[ATTACK] B:Goblin -> A:Dragon | DMG=3 | HP:10 -> 7",
    #   "[ATTACK] A:Dragon -> B:Goblin | DMG=5 | HP:7 -> 2",
    #   "[ATTACK] B:Goblin -> A:Dragon | DMG=3 | HP:7 -> 4",
    #   "[ATTACK] A:Dragon -> B:Goblin | DMG=5 | HP:2 -> 0",
    #   "[DEATH] B:Goblin defeated | NEXT=NONE",
    #   "[RESULT] WINNER=A"
    # ]

def test2():
    print("===== Test 2 =====")

    solution = Solution()
    monster1 = Monster("Warrior", 5, 4)
    monster2 = Monster("Goblin", 3, 1)
    monster3 = Monster("Orc", 10, 2)
    teamA = Team("A", [monster1])
    teamB = Team("B", [monster2, monster3])

    log = solution.simulateBattle(teamA, teamB)
    print(log)
    # Expected:
    # [
    #   "[ATTACK] A:Warrior -> B:Goblin | DMG=4 | HP:3 -> 0"
    #   "[DEATH] B:Goblin defeated | NEXT=B:Orc"
    #   "[ATTACK] A:Warrior -> B:Orc | DMG=4 | HP:10 -> 6"
    #   "[ATTACK] B:Orc -> A:Warrior | DMG=2 | HP:5 -> 3"
    #   "[ATTACK] A:Warrior -> B:Orc | DMG=4 | HP:6 -> 2"
    #   "[ATTACK] B:Orc -> A:Warrior | DMG=2 | HP:3 -> 1"
    #   "[ATTACK] A:Warrior -> B:Orc | DMG=4 | HP:2 -> 0"
    #   "[DEATH] B:Orc defeated | NEXT=NONE"
    #   "[RESULT] WINNER=A"
    # ]

def test3():
    print("===== Test 3 =====")

    solution = Solution()
    monster1 = Monster("Knight", 10, 3)
    monster2 = Monster("Mage", 6, 5)
    monster3 = Monster("Goblin", 4, 2)
    monster4 = Monster("Troll", 15, 4)
    monster5 = Monster("Dragon", 8, 6)
    teamA = Team("A", [monster1, monster2])
    teamB = Team("B", [monster3, monster4, monster5])

    log = solution.simulateBattle(teamA, teamB)
    print(log)
    # Expected:
    # [
    #   "[ATTACK] A:Knight -> B:Goblin | DMG=3 | HP:4 -> 1",
    #   "[ATTACK] B:Goblin -> A:Knight | DMG=2 | HP:10 -> 8",
    #   "[ATTACK] A:Knight -> B:Goblin | DMG=3 | HP:1 -> 0",
    #   "[DEATH] B:Goblin defeated | NEXT=B:Troll",
    #   "[ATTACK] A:Knight -> B:Troll | DMG=3 | HP:15 -> 12",
    #   "[ATTACK] B:Troll -> A:Knight | DMG=4 | HP:8 -> 4",
    #   "[ATTACK] A:Knight -> B:Troll | DMG=3 | HP:12 -> 9",
    #   "[ATTACK] B:Troll -> A:Knight | DMG=4 | HP:4 -> 0",
    #   "[DEATH] A:Knight defeated | NEXT=A:Mage",
    #   "[ATTACK] A:Mage -> B:Troll | DMG=5 | HP:9 -> 4",
    #   "[ATTACK] B:Troll -> A:Mage | DMG=4 | HP:6 -> 2",
    #   "[ATTACK] A:Mage -> B:Troll | DMG=5 | HP:4 -> 0",
    #   "[DEATH] B:Troll defeated | NEXT=B:Dragon",
    #   "[ATTACK] A:Mage -> B:Dragon | DMG=5 | HP:8 -> 3",
    #   "[ATTACK] B:Dragon -> A:Mage | DMG=6 | HP:2 -> 0",
    #   "[DEATH] A:Mage defeated | NEXT=NONE",
    #   "[RESULT] WINNER=B",
    # ]

def test4():
    print("===== Test 4 =====")

    solution = Solution()
    monster1 = Monster("Dragon", 20, 5)
    teamA = Team("A", [monster1])
    teamB = Team("B", [])

    log = solution.simulateBattle(teamA, teamB)
    print(log)
    # Expected:
    # [
    #   "[RESULT] WINNER=A"
    # ]

if __name__ == "__main__":
    test1()
    test2()
    test3()
    test4()



class Monster2:
    def __init__(self, name, health, attack, type, weakness):
        self.name = name
        self.health = health
        self.attack = attack
        self.type = type
        self.weakness = weakness

class Team2:
    def __init__(self, label, monsters):
        self.label = label
        self.monsters = monsters
        self.activeIdx = 0

    def getActive(self):
        if self.activeIdx < len(self.monsters):
            return self.monsters[self.activeIdx]
        return None

    def advanceAndNextLabel(self):
        self.activeIdx = self.activeIdx + 1
        if self.activeIdx < len(self.monsters):
            return self.label + ":" + self.monsters[self.activeIdx].name
        return "NONE"

    def hasAlive(self):
        return self.activeIdx < len(self.monsters)

class Solution2:
    def getDamage(self, attacker: Monster, defender: Monster) -> int:
        damage = attacker.attack

        if attacker.type in defender.weakness:
            damage = damage * 2
        elif defender.type in attacker.weakness:
            damage = damage // 2

        return damage

    def simulateBattle(self, teamA: Team, teamB: Team):
        events = []

        def attack(attackerTeam: Team, defenderTeam: Team) -> bool:
            attacker = attackerTeam.getActive()
            defender = defenderTeam.getActive()

            damage = self.getDamage(attacker, defender)
            before_health = defender.health
            after_health = max(before_health - damage, 0)
            defender.health = after_health

            events.append(
                f"[ATTACK] {attackerTeam.label}:{attacker.name} -> "
                f"{defenderTeam.label}:{defender.name} | "
                f"DMG={damage} | HP:{before_health} -> {after_health}"
            )

            if defender.health == 0:
                next_label = defenderTeam.advanceAndNextLabel()
                events.append(
                    f"[DEATH] {defenderTeam.label}:{defender.name} defeated | NEXT={next_label}"
                )
                return True

            return False

        while teamA.hasAlive() and teamB.hasAlive():
            defender_died = attack(teamA, teamB)

            if defender_died:
                continue

            attack(teamB, teamA)

        winner = teamA.label if teamA.hasAlive() else teamB.label
        events.append(f"[RESULT] WINNER={winner}")

        return events