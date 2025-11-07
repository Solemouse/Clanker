#!/usr/bin/env python3
"""
Text RPG — terminal-based single-file game
Filename: text_rpg.py

How to run:
    python text_rpg.py

No external dependencies (uses Python standard library).
This file implements:
 - Character creation (Warrior, Rogue, Mage) with different stats/abilities.
 - Three-stage world (Haunted Forest, Enchanted Castle, Bandit's Lair).
 - Turn-based combat with dice-roll randomness and actions (Attack, Defend, Magic, Item, Flee).
 - Inventory: find, list, use, drop items.
 - Branching choices that affect story and yield at least 3 distinct endings.
 - Error handling for invalid input, empty inventory, zero health, etc.

Author: Generated for user request
"""
import random
import sys
import textwrap
from typing import List, Dict, Optional

# -----------------------
# Utility functions
# -----------------------
def roll(sides=20):
    return random.randint(1, sides)

def ask_choice(prompt: str, choices: List[str]) -> int:
    """
    Prompt the player and return the selected index (0-based).
    Input is robust: accepts numbers or first-letter shortcuts (case-insensitive).
    """
    while True:
        print(prompt)
        for i, c in enumerate(choices, 1):
            print(f"  {i}. {c}")
        raw = input("> ").strip()
        if raw == "":
            print("Please enter a choice.")
            continue
        # try numeric
        if raw.isdigit():
            n = int(raw)
            if 1 <= n <= len(choices):
                return n-1
            else:
                print("That's not a valid number choice.")
                continue
        # try letter shortcuts
        for i, c in enumerate(choices):
            if raw.lower() == c[0].lower():
                return i
        print("I didn't understand that. Try the number or the first letter of a choice.")

def prompt_continue():
    input("\n(press Enter to continue)")

def clamp(x, a, b):
    return max(a, min(b, x))

def print_boxed(text):
    lines = textwrap.wrap(text, width=66)
    print("\n" + ("-"*70))
    for line in lines:
        print(line)
    print("-"*70 + "\n")

# -----------------------
# Game data classes
# -----------------------
class Item:
    def __init__(self, name: str, kind: str, description: str, effect: Dict):
        self.name = name
        self.kind = kind  # 'consumable', 'weapon', 'quest'
        self.description = description
        self.effect = effect  # e.g., {'heal': 25} or {'attack': 2}

    def use(self, player: 'Player'):
        msgs = []
        if self.effect.get('heal'):
            amount = self.effect['heal']
            healed = clamp(amount, 0, player.max_hp - player.hp)
            player.hp = clamp(player.hp + amount, 0, player.max_hp)
            msgs.append(f"{player.name} healed {healed} HP.")
        if self.effect.get('mp'):
            mp = self.effect['mp']
            recovered = clamp(mp, 0, player.max_mp - player.mp)
            player.mp = clamp(player.mp + mp, 0, player.max_mp)
            msgs.append(f"{player.name} recovered {recovered} MP.")
        if self.effect.get('attack'):
            player.attack += self.effect['attack']
            msgs.append(f"{player.name}'s attack increased by {self.effect['attack']} (temporary equip).")
        # more effects could be added
        return " ".join(msgs) if msgs else "Nothing seemed to happen."

class Entity:
    def __init__(self, name: str, hp: int, attack: int, defense: int, agility: int, magic: int, special: Optional[Dict]=None):
        self.name = name
        self.hp = hp
        self.max_hp = hp
        self.attack = attack
        self.defense = defense
        self.agility = agility
        self.magic = magic
        self.special = special or {}

    def alive(self):
        return self.hp > 0

class Player(Entity):
    def __init__(self, name: str, cls: str, strength: int, agility: int, magic: int):
        hp = 50 + strength * 6
        mp = 20 + magic * 5
        attack = 4 + strength * 2
        defense = 2 + strength // 2
        super().__init__(name, hp, attack, defense, agility, magic, special=None)
        self.cls = cls
        self.max_hp = hp
        self.max_mp = mp
        self.hp = hp
        self.mp = mp
        self.inventory: List[Item] = []
        self.gold = 0
        self.experience = 0
        self.choices: Dict[str, str] = {}  # store key branching choices
        self.escaped = False

    def dodge_chance(self):
        return clamp(0.03 * self.agility + 0.05, 0.02, 0.5)

# -----------------------
# World data
# -----------------------
STAGES = ["Haunted Forest", "Enchanted Castle", "Bandit's Lair"]

ITEM_POOLS = {
    0: [Item("Small Health Potion", "consumable", "Restores 25 HP.", {'heal': 25}),
        Item("Antitoxin", "consumable", "Cures minor venom (flavor).", {'mp': 0})],
    1: [Item("Greater Health Potion", "consumable", "Restores 50 HP.", {'heal': 50}),
        Item("Magic Tonic", "consumable", "Restores 30 MP.", {'mp': 30}),
        Item("Knight's Blade", "weapon", "Increases attack by 2 when used.", {'attack': 2})],
    2: [Item("Elixir of Fortitude", "consumable", "Restores 75 HP.", {'heal': 75}),
        Item("Bandit's Dagger", "weapon", "Small but keen. +1 attack.", {'attack': 1})]
}

def make_enemy(stage_idx: int) -> Entity:
    if stage_idx == 0:
        pick = random.choice(["Feral Wolf", "Giant Spider", "Restless Ghost"])
        if pick == "Feral Wolf":
            return Entity("Feral Wolf", 30, 6, 2, 7, 0, {'bite': True})
        if pick == "Giant Spider":
            return Entity("Giant Spider", 28, 5, 3, 8, 0, {'poison': 4})
        return Entity("Restless Ghost", 26, 7, 1, 3, 5, {'ethereal': True})
    if stage_idx == 1:
        pick = random.choice(["Castle Knight", "Animated Armor", "Acolyte"])
        if pick == "Castle Knight":
            return Entity("Castle Knight", 45, 9, 6, 4, 0, {'shield_bash': True})
        if pick == "Animated Armor":
            return Entity("Animated Armor", 48, 8, 8, 2, 0, {'resist': True})
        return Entity("Acolyte", 34, 5, 2, 5, 8, {'magic_missile': True})
    # stage 2
    pick = random.choice(["Bandit Thug", "Sneaky Archer", "Bandit Captain"])
    if pick == "Bandit Thug":
        return Entity("Bandit Thug", 36, 8, 3, 6, 0, {'steal': True})
    if pick == "Sneaky Archer":
        return Entity("Sneaky Archer", 30, 10, 2, 9, 0, {'ranged': True})
    return Entity("Bandit Captain", 60, 12, 5, 6, 3, {'fury': True})

# -----------------------
# Core Game class
# -----------------------
class Game:
    def __init__(self):
        self.player: Optional[Player] = None
        self.stage_idx = 0
        self.log: List[str] = []
        self.current_enemy: Optional[Entity] = None
        self.running = True

    def println(self, s=""):
        print(s)

    def info(self, s: str):
        self.log.append(s)
        if len(self.log) > 6:
            self.log.pop(0)
        print_boxed(s)

    def start(self):
        self.print_intro()
        while self.running:
            if not self.player:
                self.character_creation()
            else:
                self.explore_loop()

    def print_intro(self):
        print("="*70)
        print("WELCOME to Clanker's Text RPG")
        print("A compact terminal RPG implementing character creation, multi-stage story,")
        print("turn-based combat, inventory, branching choices, and multiple endings.")
        print("="*70)
        prompt_continue()

    # Character creation
    def character_creation(self):
        print("\n-- Character Creation --")
        name = input("Enter your character name (or blank for 'Hero'): ").strip() or "Hero"
        cls_idx = ask_choice("Choose your class:", ["Warrior (strong)", "Rogue (agile)", "Mage (magic)"])
        if cls_idx == 0:
            cls_name = "Warrior"
            p = Player(name, cls_name, strength=8, agility=4, magic=1)
        elif cls_idx == 1:
            cls_name = "Rogue"
            p = Player(name, cls_name, strength=5, agility=8, magic=1)
        else:
            cls_name = "Mage"
            p = Player(name, cls_name, strength=3, agility=4, magic=9)
        # starter items & gold
        p.inventory.append(Item("Small Health Potion", "consumable", "Recovers 25 HP.", {'heal': 25}))
        p.inventory.append(Item("Torch", "quest", "Useful in dark places.", {}))
        p.gold = 15
        self.player = p
        self.info(f"{p.name} the {p.cls} enters the {STAGES[self.stage_idx]}!")
        prompt_continue()

    # Exploration loop
    def explore_loop(self):
        print("\n" + "="*70)
        print(f"Location: {STAGES[self.stage_idx]}")
        print(f"HP: {self.player.hp}/{self.player.max_hp}  MP: {self.player.mp}/{self.player.max_mp}  Gold: {self.player.gold}  XP: {self.player.experience}")
        print("- Recent: ")
        for l in self.log:
            print("  " + l)
        print("-"*70)
        choice = ask_choice("What will you do?", ["Move Forward", "Search Area", "Open Inventory", "Rest", "Quit Game"])
        if choice == 0:
            self.progress_story()
        elif choice == 1:
            self.search_area()
        elif choice == 2:
            self.inventory_menu()
        elif choice == 3:
            self.rest_action()
        elif choice == 4:
            confirm = ask_choice("Are you sure you want to quit?", ["Yes", "No"])
            if confirm == 0:
                print("Goodbye — progress won't be saved.")
                sys.exit(0)

    # Explore actions
    def search_area(self):
        pool = ITEM_POOLS.get(self.stage_idx, [])
        if pool and random.random() < 0.65:
            found = random.choice(pool)
            copy = Item(found.name, found.kind, found.description, dict(found.effect))
            self.player.inventory.append(copy)
            self.info(f"You found: {copy.name}!")
        else:
            self.info("You searched but found nothing.")
        prompt_continue()

    def rest_action(self):
        if random.random() < 0.25:
            self.info("You are ambushed while resting!")
            prompt_continue()
            self.start_combat()
        else:
            heal = min(15, self.player.max_hp - self.player.hp)
            mp_gain = min(10, self.player.max_mp - self.player.mp)
            self.player.hp += heal
            self.player.mp += mp_gain
            self.info(f"You rest and recover {heal} HP and {mp_gain} MP.")
            prompt_continue()

    def progress_story(self):
        # stage-specific events
        if self.stage_idx == 0:
            # Haunted Forest: random combat or traveler
            if random.random() < 0.5:
                self.info("A shadow lunges at you from the pines!")
                self.start_combat()
            else:
                self.info("You encounter a wary traveler asking for help.")
                c = ask_choice("Do you help them?", ["Help the traveler", "Ignore and move on"])
                if c == 0:
                    self.info("You help the traveler; they give you a blessing.")
                    self.player.experience += 8
                    # possible item reward
                    if random.random() < 0.6:
                        reward = Item("Traveler's Charm", "quest", "Luck charm.", {})
                        self.player.inventory.append(reward)
                        self.info("You receive a Traveler's Charm.")
                    self.player.choices['helped_traveler'] = 'yes'
                else:
                    self.info("You ignore the traveler.")
                    self.player.choices['helped_traveler'] = 'no'
            prompt_continue()
        elif self.stage_idx == 1:
            # Enchanted Castle: guards or dragon choice
            if random.random() < 0.45:
                self.info("Castle guards rush to intercept you!")
                self.start_combat()
            else:
                self.info("An ancient guardian dragon blocks a grand door.")
                c = ask_choice("How do you approach the dragon?", ["Befriend the dragon (talk)", "Challenge the dragon (fight)"])
                if c == 0:
                    self.info("You attempt to befriend the dragon; it listens to you.")
                    self.player.choices['dragon'] = 'befriend'
                    # befriending grants advantage later
                    self.player.experience += 12
                else:
                    self.info("You choose to challenge the dragon-like guardian.")
                    self.player.choices['dragon'] = 'fight'
                    self.start_combat()
            prompt_continue()
        elif self.stage_idx == 2:
            # Bandit's lair: final area — heavy combat or sneak
            self.info("You reach the heart of the Bandit's Lair.")
            if random.random() < 0.5:
                self.info("The Bandit Captain appears!")
                self.start_combat(final=True)
            else:
                self.info("You stealth forward and find a stash.")
                if random.random() < 0.6:
                    item = random.choice(ITEM_POOLS[2])
                    self.player.inventory.append(Item(item.name, item.kind, item.description, dict(item.effect)))
                    self.info(f"You find a hidden stash: {item.name}")
            prompt_continue()
        # after events, offer to proceed to next stage if not final
        if self.stage_idx < len(STAGES)-1:
            proceed = ask_choice("Proceed to the next area?", ["Yes", "No (stay/explore more)"])
            if proceed == 0:
                self.stage_idx += 1
                self.info(f"You move onward to the {STAGES[self.stage_idx]}.")
            else:
                self.info("You stay and explore more here.")
        else:
            # If at the end, determine ending if not in active combat
            if not self.current_enemy:
                self.determine_ending()

    # Combat
    def start_combat(self, final=False):
        if final and self.stage_idx == 2:
            enemy = Entity("Bandit Lord", hp=90, attack=14, defense=6, agility=6, magic=3, special={'boss': True})
        else:
            enemy = make_enemy(self.stage_idx)
        self.current_enemy = enemy
        self.info(f"You engage {enemy.name}!")
        # Combat loop
        while self.current_enemy and self.current_enemy.alive() and self.player.alive():
            print(f"\n-- Combat vs {self.current_enemy.name} --")
            print(f"{self.current_enemy.name} HP: {self.current_enemy.hp}/{self.current_enemy.max_hp}")
            print(f"You: {self.player.hp}/{self.player.max_hp} HP  {self.player.mp}/{self.player.max_mp} MP")
            choice = ask_choice("Choose your action:", ["Attack", "Defend", "Use Magic", "Use Item", "Attempt Flee"])
            if choice == 0:
                self.player_attack()
            elif choice == 1:
                self.info("You brace yourself. Defense temporarily rises.")
                self.player.defense += 2
                self.enemy_turn()
                self.player.defense -= 2
            elif choice == 2:
                if self.player.mp < 8:
                    self.info("Not enough MP!")
                else:
                    self.player.mp -= 8
                    dmg = roll(8) + self.player.magic * 3
                    self.current_enemy.hp -= dmg
                    self.info(f"You cast magic and deal {dmg} damage.")
            elif choice == 3:
                self.inventory_menu(in_combat=True)
            elif choice == 4:
                chance = 0.4 + (self.player.agility - self.current_enemy.agility) * 0.03
                if random.random() < chance:
                    self.info("You flee successfully.")
                    self.player.escaped = True
                    self.current_enemy = None
                    break
                else:
                    self.info("Flee attempt failed!")
                    self.enemy_turn()
            # check enemy death
            if self.current_enemy and self.current_enemy.hp <= 0:
                self.info(f"You defeated the {self.current_enemy.name}!")
                self.post_combat_win()
                self.current_enemy = None
                break
            # enemy acts if still alive
            if self.current_enemy and self.current_enemy.alive():
                self.enemy_turn()
            # check player death
            if not self.player.alive():
                self.info("You have been defeated...")
                self.determine_ending(dead=True)
                break

    def player_attack(self):
        roll_player = roll(20) + self.player.attack
        roll_enemy = roll(20) + (self.current_enemy.defense if self.current_enemy else 0)
        if roll_player >= roll_enemy:
            base = random.randint(4, 8) + self.player.attack
            crit = 1
            if roll_player - roll_enemy > 8:
                crit = 2
            dmg = base * crit
            self.current_enemy.hp -= dmg
            if crit > 1:
                self.info(f"Critical hit! You deal {dmg} damage.")
            else:
                self.info(f"You hit for {dmg} damage.")
        else:
            self.info("Your attack missed or was parried.")

    def enemy_turn(self):
        e = self.current_enemy
        if not e or not e.alive():
            return
        # enemy decides action
        if 'fury' in e.special and random.random() < 0.15:
            dmg = random.randint(8, 16) + e.attack
            self.info(f"{e.name} unleashes a furious strike for {dmg} damage!")
            self.damage_player(dmg)
        elif 'poison' in e.special and random.random() < 0.12:
            dmg = e.special['poison']
            self.info(f"{e.name} bites and injects poison for {dmg} damage!")
            self.damage_player(dmg)
        else:
            roll_enemy = roll(20) + e.attack
            roll_player = roll(20) + self.player.defense
            if roll_enemy >= roll_player:
                dmg = random.randint(3, 8) + e.attack
                self.info(f"{e.name} hits you for {dmg} damage.")
                self.damage_player(dmg)
            else:
                self.info(f"{e.name}'s attack missed you.")

    def damage_player(self, dmg):
        if random.random() < self.player.dodge_chance():
            self.info("You nimbly dodge the attack!")
            return
        final = max(1, dmg - self.player.defense)
        self.player.hp = max(0, self.player.hp - final)
        self.info(f"You take {final} damage. (HP: {self.player.hp}/{self.player.max_hp})")

    def post_combat_win(self):
        gained_gold = random.randint(5, 25)
        xp = random.randint(10, 30)
        if self.current_enemy and 'boss' in self.current_enemy.special:
            gained_gold += 60
            xp += 40
        self.player.gold += gained_gold
        self.player.experience += xp
        # item drop
        if random.random() < 0.55:
            pool = ITEM_POOLS.get(self.stage_idx, [])
            if pool:
                pick = random.choice(pool)
                copy = Item(pick.name, pick.kind, pick.description, dict(pick.effect))
                self.player.inventory.append(copy)
                self.info(f"Loot: {copy.name}. Gold +{gained_gold}, XP +{xp}.")
                return
        self.info(f"Gold +{gained_gold}, XP +{xp}.")

    # Inventory menu
    def inventory_menu(self, in_combat=False):
        while True:
            print("\n-- Inventory --")
            if not self.player.inventory:
                print("  (empty)")
            else:
                for idx, it in enumerate(self.player.inventory, 1):
                    print(f"  {idx}. {it.name} ({it.kind}) - {it.description}")
            print(f"  {len(self.player.inventory)+1}. Back")
            raw = input("> ").strip()
            if raw.isdigit():
                n = int(raw)
                if 1 <= n <= len(self.player.inventory):
                    item = self.player.inventory[n-1]
                    if in_combat:
                        # use item immediately if possible
                        if item.kind == 'consumable':
                            msg = item.use(self.player)
                            self.info(msg)
                            self.player.inventory.pop(n-1)
                            # after using item in combat, enemy acts
                            if self.current_enemy and self.current_enemy.alive():
                                self.enemy_turn()
                            # back to combat
                            return
                        else:
                            # equip or drop choices out of combat; in combat restrict to consumables
                            print("You can only use consumable items during combat.")
                            continue
                    else:
                        # out of combat: use / drop / cancel
                        choice = ask_choice(f"Use or drop {item.name}?", ["Use", "Drop", "Back"])
                        if choice == 0:
                            msg = item.use(self.player)
                            self.info(msg)
                            if item.kind == 'consumable':
                                self.player.inventory.pop(n-1)
                        elif choice == 1:
                            self.player.inventory.pop(n-1)
                            self.info(f"You dropped {item.name}.")
                        else:
                            pass
                        continue
                elif n == len(self.player.inventory)+1:
                    return
                else:
                    print("Invalid number.")
            else:
                print("Enter the number corresponding to the item or 'Back'.")

    # Endings
    def determine_ending(self, dead=False):
        p = self.player
        if dead:
            print_boxed("You died. The land remains troubled. (Bad Ending)")
            self.running = False
            return
        # Good ending: befriended dragon or high xp/gold
        if p.choices.get('dragon') == 'befriend':
            print_boxed("You befriended the ancient guardian. With its aid, peace returns. (Good Ending)")
        elif p.choices.get('fled', 0) >= 2 or p.hp <= 0:
            print_boxed("Your cowardice allowed bandits to thrive. Villagers suffer. (Bad Ending)")
        else:
            if p.experience > 100 or p.gold > 120:
                print_boxed("You cleared the threats and became a celebrated hero. (Good Ending)")
            elif p.experience > 40:
                print_boxed("You survived and continue as a wandering adventurer. (Neutral Ending)")
            else:
                print_boxed("You return home with modest tales — not a legend, but alright. (Neutral Ending)")
        print("\nThanks for playing!")
        self.running = False

# -----------------------
# Main
# -----------------------
def main():
    random.seed()
    game = Game()
    game.start()
    print("\nExiting...")

if __name__ == "__main__":
    main()
