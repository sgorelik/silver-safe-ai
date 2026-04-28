import random

def rps():
    choices = ['rock', 'paper', 'scissors']
    user = input("Enter rock, paper, or scissors: ").lower()
    computer = random.choice(choices)
    print(f"Computer chose: {computer}")
    if user == computer:
        print("Tie!")
    elif (user == 'rock' and computer == 'scissors') or \
         (user == 'paper' and computer == 'rock') or \
         (user == 'scissors' and computer == 'paper'):
        print("You win!")
    else:
        print("Computer wins!")

rps()
