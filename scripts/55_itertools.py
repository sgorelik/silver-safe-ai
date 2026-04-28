import itertools

print(list(itertools.combinations([1,2,3,4], 2)))
print(list(itertools.permutations('ABC', 2)))
print(list(itertools.chain([1,2], [3,4], [5,6])))

data = [('A', 1), ('A', 2), ('B', 3), ('B', 4), ('C', 5)]
for key, group in itertools.groupby(data, key=lambda x: x[0]):
    print(key, list(group))
