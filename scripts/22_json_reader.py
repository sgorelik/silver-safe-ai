import json

def read_json(filepath):
    with open(filepath, 'r') as f:
        data = json.load(f)
    return data

data = {"name": "Alice", "age": 30, "city": "NYC"}
with open("data.json", "w") as f:
    json.dump(data, f, indent=2)

print(read_json("data.json"))
