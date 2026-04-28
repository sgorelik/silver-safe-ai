import os

def bulk_rename(folder, prefix):
    for i, filename in enumerate(os.listdir(folder)):
        ext = os.path.splitext(filename)[1]
        new_name = f"{prefix}_{i+1:03d}{ext}"
        os.rename(
            os.path.join(folder, filename),
            os.path.join(folder, new_name)
        )
        print(f"{filename} -> {new_name}")

bulk_rename('./images', 'photo')
