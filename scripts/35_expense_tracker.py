expenses = []

def add_expense(category, amount):
    expenses.append({"category": category, "amount": amount})

def summary():
    total = sum(e["amount"] for e in expenses)
    by_cat = {}
    for e in expenses:
        by_cat[e["category"]] = by_cat.get(e["category"], 0) + e["amount"]
    print(f"Total: ${total:.2f}")
    for cat, amt in by_cat.items():
        print(f"  {cat}: ${amt:.2f}")

add_expense("Food", 45.00)
add_expense("Transport", 12.50)
add_expense("Food", 30.00)
add_expense("Entertainment", 60.00)
summary()
