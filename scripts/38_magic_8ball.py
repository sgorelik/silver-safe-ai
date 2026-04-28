import random

responses = [
    "It is certain.", "Without a doubt.", "Yes, definitely.",
    "Reply hazy, try again.", "Ask again later.", "Cannot predict now.",
    "Don't count on it.", "My reply is no.", "Very doubtful."
]

def magic_8_ball(question):
    print(f"Q: {question}")
    print(f"A: {random.choice(responses)}")

magic_8_ball("Will it rain tomorrow?")
