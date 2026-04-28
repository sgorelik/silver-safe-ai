import random

def roll_dice(sides=6, count=1):
    rolls = [random.randint(1, sides) for _ in range(count)]
    print(f"Rolled {count}d{sides}: {rolls} (Total: {sum(rolls)})")

roll_dice(6, 2)
roll_dice(20, 1)
