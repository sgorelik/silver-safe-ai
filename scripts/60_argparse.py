import argparse

parser = argparse.ArgumentParser(description='A sample CLI tool')
parser.add_argument('name', help='Your name')
parser.add_argument('--age', type=int, default=0, help='Your age')
parser.add_argument('--verbose', action='store_true', help='Verbose output')

args = parser.parse_args(['Alice', '--age', '30', '--verbose'])

if args.verbose:
    print(f"Hello, {args.name}! You are {args.age} years old.")
else:
    print(f"Hello, {args.name}!")
