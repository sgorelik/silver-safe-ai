import zipfile

def unzip(zip_path, dest='.'):
    with zipfile.ZipFile(zip_path, 'r') as zf:
        zf.extractall(dest)
    print(f"Extracted to {dest}")

unzip("archive.zip", "./extracted")
