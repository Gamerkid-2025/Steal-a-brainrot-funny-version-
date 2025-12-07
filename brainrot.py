#!/usr/bin/env python3
"""
brainrot_game.py

Simple terminal game "Steal the Brainrot" with belts and money.
Save as brainrot_game.py and run: python brainrot_game.py
"""

import random
import os
import time

WIDTH = 11
HEIGHT = 9
NPC_COUNT = 4
TARGET_BRAINROTS = 3
MAX_ALERTS = 3

# Economy / belt settings
BRAINROT_INCOME = 1               # coins per brainrot each turn
STARTING_MONEY = 0
BELT_COST = 10                    # cost to buy one belt
BELT_CAPACITY_INCREASE = 2        # capacity increase per belt

def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

class Entity:
    def __init__(self, x, y):
        self.x = x
        self.y = y

class Player(Entity):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.stealth = 5        # higher is better
        self.brainrots = 0
        self.alerts = 0
        self.money = STARTING_MONEY
        self.capacity = 1       # how many brainrots you can carry
        self.belts = 0

class NPC(Entity):
    def __init__(self, x, y):
        super().__init__(x, y)
        self.alertness = random.randint(2, 8)  # higher = harder to steal
        self.has_brainrot = True

def place_entities(count, exclude):
    positions = []
    while len(positions) < count:
        x = random.randint(0, WIDTH - 1)
        y = random.randint(0, HEIGHT - 1)
        if (x, y) in exclude or (x, y) in positions:
            continue
        positions.append((x, y))
    return positions

def draw_board(player, npcs):
    grid = [['.' for _ in range(WIDTH)] for _ in range(HEIGHT)]
    for npc in npcs:
        symbol = 'N' if npc.has_brainrot else 'n'  # uppercase if still carrying brainrot
        grid[npc.y][npc.x] = symbol
    grid[player.y][player.x] = '@'
    lines = []
    for row in grid:
        lines.append(' '.join(row))
    return '\n'.join(lines)

def find_adjacent_npc(player, npcs):
    for npc in npcs:
        if abs(npc.x - player.x) + abs(npc.y - player.y) == 1:
            return npc
    return None

def move_entity(ent, dx, dy):
    nx = ent.x + dx
    ny = ent.y + dy
    if 0 <= nx < WIDTH and 0 <= ny < HEIGHT:
        ent.x = nx
        ent.y = ny

def npc_step(npc, player):
    # simple random move, but avoid stepping on player
    dirs = [(0,1),(0,-1),(1,0),(-1,0),(0,0)]
    random.shuffle(dirs)
    for dx, dy in dirs:
        nx = npc.x + dx
        ny = npc.y + dy
        if 0 <= nx < WIDTH and 0 <= ny < HEIGHT and not (nx == player.x and ny == player.y):
            npc.x = nx
            npc.y = ny
            return

def attempt_steal(player, npc):
    if not npc.has_brainrot:
        return False, "They don't have brainrot anymore."

    if player.brainrots >= player.capacity:
        return False, "Your belt is full! Buy a belt to carry more brainrots."

    # success probability based on relative stats
    chance = player.stealth / (player.stealth + npc.alertness)
    roll = random.random()
    if roll < chance:
        npc.has_brainrot = False
        player.brainrots += 1
        return True, "Success! You sneakily took their brainrot."
    else:
        # failure consequence: NPC raises alarm sometimes
        player.alerts += 1
        caught_chance = npc.alertness / 12.0  # higher alertness -> more chance to immediately get caught
        if random.random() < caught_chance:
            return False, "Caught! They raised an alarm!"
        else:
            return False, "Failed to steal. You barely got away."

def buy_belt(player):
    if player.money < BELT_COST:
        return False, f"You need {BELT_COST} coins to buy a belt."
    player.money -= BELT_COST
    player.belts += 1
    player.capacity += BELT_CAPACITY_INCREASE
    return True, f"You bought a belt! Capacity increased to {player.capacity}."

def collect_income(player):
    income = player.brainrots * BRAINROT_INCOME
    if income > 0:
        player.money += income
    return income

def print_status(player):
    print(f"Brainrots: {player.brainrots}/{TARGET_BRAINROTS}   Capacity: {player.capacity} (Belts: {player.belts})   Alerts: {player.alerts}/{MAX_ALERTS}")
    print(f"Money: {player.money} coins   Income per turn: {player.brainrots * BRAINROT_INCOME} coins")
    print("Controls: W/A/S/D to move, E to attempt steal (when next to N), B to buy a belt, Q to quit")

def game_loop():
    # initial placement
    player_start = (WIDTH // 2, HEIGHT // 2)
    npc_positions = place_entities(NPC_COUNT, exclude={player_start})
    npcs = [NPC(x, y) for x, y in npc_positions]
    player = Player(*player_start)

    while True:
        clear()
        board = draw_board(player, npcs)
        print(board)
        print()
        print_status(player)

        # collect passive income each turn (shows up before player input)
        income = collect_income(player)
        if income > 0:
            print(f"\nYour brainrots produced {income} coins this turn!")
        # check win/lose
        if player.brainrots >= TARGET_BRAINROTS:
            print("\nYou collected enough brainrots! You win! 🎉")
            break
        if player.alerts >= MAX_ALERTS:
            print("\nToo many alerts. Guards caught you. Game over.")
            break

        cmd = input("\nYour move: ").strip().lower()
        if not cmd:
            continue
        if cmd == 'q':
            print("Quitting. Bye!")
            break
        dx = dy = 0
        if cmd[0] == 'w':
            dy = -1
        elif cmd[0] == 's':
            dy = 1
        elif cmd[0] == 'a':
            dx = -1
        elif cmd[0] == 'd':
            dx = 1
        elif cmd[0] == 'e':
            adj = find_adjacent_npc(player, npcs)
            if adj:
                success, message = attempt_steal(player, adj)
                print("\n" + message)
                if success:
                    print("They look confused... you slipped away.")
                else:
                    print("Watch out!")
                time.sleep(1.0)
            else:
                print("\nNo one to steal from next to you.")
                time.sleep(0.8)
            # after action, NPCs still move below
            for npc in npcs:
                npc_step(npc, player)
            continue
        elif cmd[0] == 'b':
            # buy a belt
            success, message = buy_belt(player)
            print("\n" + message)
            time.sleep(1.0)
            # NPCs move after shop action too
            for npc in npcs:
                npc_step(npc, player)
            continue
        else:
            print("Unknown command. Use W/A/S/D/E/B.")
            time.sleep(0.7)
            continue

        # move player
        if dx != 0 or dy != 0:
            move_entity(player, dx, dy)
            # NPCs make moves too
            for npc in npcs:
                npc_step(npc, player)
        # small pause to make UI readable
        time.sleep(0.05)

if __name__ == '__main__':
    print("Welcome to 'Steal the Brainrot' — silly fictional game.")
    print("Goal: collect brainrots from NPCs without getting caught.")
    print(f"Belts cost {BELT_COST} coins and increase capacity by {BELT_CAPACITY_INCREASE}.")
    input("Press Enter to start...")
    game_loop()