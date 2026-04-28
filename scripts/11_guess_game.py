import random

def guess_game():
    number = random.randint(1, 100)
    attempts = 0
    while True:
        guess = int(input("Guess (1-100): "))
        attempts += 1
        if guess < number:
            print("Too low!")
        elif guess > number:
            print("Too high!")
        else:
            print(f"Correct in {attempts} attempts!")
            break

guess_game()
