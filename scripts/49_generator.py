def infinite_counter(start=0, step=1):
    n = start
    while True:
        yield n
        n += step

counter = infinite_counter(0, 2)
for _ in range(10):
    print(next(counter), end=' ')
