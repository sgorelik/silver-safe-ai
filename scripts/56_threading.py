import threading, time

def worker(name, delay):
    print(f"{name} starting")
    time.sleep(delay)
    print(f"{name} done")

threads = [
    threading.Thread(target=worker, args=(f"Thread-{i}", i * 0.5))
    for i in range(1, 4)
]

for t in threads:
    t.start()
for t in threads:
    t.join()
print("All threads complete")
