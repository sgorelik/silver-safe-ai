import csv

def read_csv(filepath):
    with open(filepath, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            print(row)

with open("sample.csv", "w", newline='') as f:
    writer = csv.DictWriter(f, fieldnames=["name", "score"])
    writer.writeheader()
    writer.writerows([{"name": "Alice", "score": 95}, {"name": "Bob", "score": 87}])

read_csv("sample.csv")
