contacts = {}

def add_contact(name, phone):
    contacts[name] = phone
    print(f"Added {name}")

def search_contact(name):
    return contacts.get(name, "Not found")

def list_contacts():
    for name, phone in contacts.items():
        print(f"{name}: {phone}")

add_contact("Alice", "555-1234")
add_contact("Bob", "555-5678")
list_contacts()
print(search_contact("Alice"))
