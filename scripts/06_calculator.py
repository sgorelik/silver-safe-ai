def calculate(a, op, b):
    ops = {'+': a+b, '-': a-b, '*': a*b, '/': a/b if b != 0 else 'Error'}
    return ops.get(op, 'Invalid operator')

print(calculate(10, '+', 5))
print(calculate(20, '/', 4))
