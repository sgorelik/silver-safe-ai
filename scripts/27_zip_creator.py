import zipfile, os

def create_zip(zip_name, files):
    with zipfile.ZipFile(zip_name, 'w') as zf:
        for file in files:
            zf.write(file)
    print(f"Created {zip_name}")

for name in ["a.txt", "b.txt"]:
    with open(name, 'w') as f:
        f.write("sample")

create_zip("archive.zip", ["a.txt", "b.txt"])
