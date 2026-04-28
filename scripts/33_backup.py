import shutil, os
from datetime import datetime

def backup(src, dest_dir):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    dest = os.path.join(dest_dir, f"backup_{timestamp}")
    shutil.copytree(src, dest)
    print(f"Backed up to {dest}")

os.makedirs("./source_folder", exist_ok=True)
os.makedirs("./backups", exist_ok=True)
with open("./source_folder/data.txt", "w") as f:
    f.write("important data")

backup("./source_folder", "./backups")
