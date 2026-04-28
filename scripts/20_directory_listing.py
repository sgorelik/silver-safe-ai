import os

def list_directory(path='.'):
    for item in os.listdir(path):
        full = os.path.join(path, item)
        kind = 'DIR' if os.path.isdir(full) else 'FILE'
        print(f"[{kind}] {item}")

list_directory()
