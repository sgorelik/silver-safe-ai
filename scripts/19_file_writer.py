def write_file(filepath, content):
    with open(filepath, 'w') as f:
        f.write(content)
    print(f"Written to {filepath}")

write_file("output.txt", "Hello from Python!")
