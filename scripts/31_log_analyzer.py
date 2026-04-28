from collections import Counter

def analyze_log(filepath):
    with open(filepath) as f:
        lines = f.readlines()
    levels = [line.split()[0] for line in lines if line.strip()]
    counts = Counter(levels)
    for level, count in counts.most_common():
        print(f"{level}: {count}")

with open("app.log", "w") as f:
    f.write("ERROR Something broke\nINFO Server started\nWARN Low memory\nERROR Timeout\nINFO Request handled\n")

analyze_log("app.log")
