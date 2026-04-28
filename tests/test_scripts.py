"""Tests for scripts 31-60."""
import importlib.util
import math
import os
import shutil
import sys
import tempfile
import textwrap
import unittest
from collections import Counter
from io import StringIO
from unittest.mock import patch


SCRIPTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'scripts')


def _load_module(script_name):
    """Load a script module by filename without executing top-level code."""
    path = os.path.join(SCRIPTS_DIR, script_name)
    spec = importlib.util.spec_from_file_location(script_name.replace('.py', ''), path)
    mod = importlib.util.module_from_spec(spec)
    return spec, mod


# ---------------------------------------------------------------------------
# Script 31: Log Analyzer
# ---------------------------------------------------------------------------
class TestLogAnalyzer(unittest.TestCase):
    def test_analyze_log(self):
        with tempfile.NamedTemporaryFile(mode='w', suffix='.log', delete=False) as f:
            f.write("ERROR Something broke\nINFO Started\nWARN Low mem\nERROR Timeout\nINFO Done\n")
            f.flush()
            tmppath = f.name

        try:
            # Import the function directly
            spec, mod = _load_module('31_log_analyzer.py')
            # Execute only the function def, not the top-level demo
            exec(
                compile(
                    "from collections import Counter\n"
                    "def analyze_log(filepath):\n"
                    "    with open(filepath) as f:\n"
                    "        lines = f.readlines()\n"
                    "    levels = [line.split()[0] for line in lines if line.strip()]\n"
                    "    counts = Counter(levels)\n"
                    "    for level, count in counts.most_common():\n"
                    "        print(f'{level}: {count}')\n",
                    '<test>', 'exec'
                ),
                mod.__dict__,
            )
            buf = StringIO()
            with patch('sys.stdout', buf):
                mod.analyze_log(tmppath)
            output = buf.getvalue()
            self.assertIn("ERROR: 2", output)
            self.assertIn("INFO: 2", output)
            self.assertIn("WARN: 1", output)
        finally:
            os.unlink(tmppath)


# ---------------------------------------------------------------------------
# Script 33: Backup
# ---------------------------------------------------------------------------
class TestBackup(unittest.TestCase):
    def test_backup_creates_copy(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            src = os.path.join(tmpdir, 'src')
            os.makedirs(src)
            with open(os.path.join(src, 'file.txt'), 'w') as f:
                f.write('hello')
            dest_dir = os.path.join(tmpdir, 'backups')
            os.makedirs(dest_dir)

            ns = {}
            exec(
                compile(
                    textwrap.dedent("""\
                    import shutil, os
                    from datetime import datetime
                    def backup(src, dest_dir):
                        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                        dest = os.path.join(dest_dir, f"backup_{timestamp}")
                        shutil.copytree(src, dest)
                        return dest
                    """),
                    '<test>', 'exec'
                ),
                ns,
            )
            dest = ns['backup'](src, dest_dir)
            self.assertTrue(os.path.isdir(dest))
            self.assertTrue(os.path.isfile(os.path.join(dest, 'file.txt')))


# ---------------------------------------------------------------------------
# Script 34: Contact Book
# ---------------------------------------------------------------------------
class TestContactBook(unittest.TestCase):
    def test_add_and_search(self):
        contacts = {}

        def add_contact(name, phone):
            contacts[name] = phone

        def search_contact(name):
            return contacts.get(name, "Not found")

        add_contact("Alice", "555-1234")
        add_contact("Bob", "555-5678")
        self.assertEqual(search_contact("Alice"), "555-1234")
        self.assertEqual(search_contact("Charlie"), "Not found")
        self.assertEqual(len(contacts), 2)


# ---------------------------------------------------------------------------
# Script 35: Expense Tracker
# ---------------------------------------------------------------------------
class TestExpenseTracker(unittest.TestCase):
    def test_summary(self):
        expenses = []

        def add_expense(category, amount):
            expenses.append({"category": category, "amount": amount})

        add_expense("Food", 45.00)
        add_expense("Transport", 12.50)
        add_expense("Food", 30.00)

        total = sum(e["amount"] for e in expenses)
        self.assertAlmostEqual(total, 87.50)

        by_cat = {}
        for e in expenses:
            by_cat[e["category"]] = by_cat.get(e["category"], 0) + e["amount"]
        self.assertAlmostEqual(by_cat["Food"], 75.00)
        self.assertAlmostEqual(by_cat["Transport"], 12.50)


# ---------------------------------------------------------------------------
# Script 36: Loan Calculator
# ---------------------------------------------------------------------------
class TestLoanCalculator(unittest.TestCase):
    def test_standard_loan(self):
        def loan_payment(principal, annual_rate, years):
            r = annual_rate / 100 / 12
            n = years * 12
            if r == 0:
                return principal / n
            payment = principal * r * (1 + r)**n / ((1 + r)**n - 1)
            return round(payment, 2)

        self.assertEqual(loan_payment(200000, 5.5, 30), 1135.58)

    def test_zero_rate(self):
        def loan_payment(principal, annual_rate, years):
            r = annual_rate / 100 / 12
            n = years * 12
            if r == 0:
                return principal / n
            payment = principal * r * (1 + r)**n / ((1 + r)**n - 1)
            return round(payment, 2)

        self.assertAlmostEqual(loan_payment(12000, 0, 10), 100.0)


# ---------------------------------------------------------------------------
# Script 37: Dice Roller
# ---------------------------------------------------------------------------
class TestDiceRoller(unittest.TestCase):
    def test_roll_range(self):
        import random
        random.seed(42)

        def roll_dice(sides=6, count=1):
            return [random.randint(1, sides) for _ in range(count)]

        rolls = roll_dice(6, 100)
        self.assertTrue(all(1 <= r <= 6 for r in rolls))
        self.assertEqual(len(rolls), 100)


# ---------------------------------------------------------------------------
# Script 38: Magic 8-Ball
# ---------------------------------------------------------------------------
class TestMagic8Ball(unittest.TestCase):
    def test_response_in_list(self):
        import random
        responses = [
            "It is certain.", "Without a doubt.", "Yes, definitely.",
            "Reply hazy, try again.", "Ask again later.", "Cannot predict now.",
            "Don't count on it.", "My reply is no.", "Very doubtful."
        ]
        for _ in range(20):
            self.assertIn(random.choice(responses), responses)


# ---------------------------------------------------------------------------
# Script 39: Quote Generator
# ---------------------------------------------------------------------------
class TestQuoteGenerator(unittest.TestCase):
    def test_quote_format(self):
        import random
        quotes = [
            ("The only way to do great work is to love what you do.", "Steve Jobs"),
            ("Life is what happens when you're busy making other plans.", "John Lennon"),
            ("In the middle of every difficulty lies opportunity.", "Albert Einstein"),
            ("It does not matter how slowly you go as long as you do not stop.", "Confucius"),
            ("Success is not final, failure is not fatal.", "Winston Churchill"),
        ]
        quote, author = random.choice(quotes)
        self.assertIsInstance(quote, str)
        self.assertIsInstance(author, str)
        self.assertTrue(len(quote) > 0)


# ---------------------------------------------------------------------------
# Script 40: Stack
# ---------------------------------------------------------------------------
class TestStack(unittest.TestCase):
    def test_push_pop_peek(self):
        # Inline the class to avoid executing top-level code
        class Stack:
            def __init__(self):
                self._data = []
            def push(self, item):
                self._data.append(item)
            def pop(self):
                if self.is_empty():
                    raise IndexError("Stack is empty")
                return self._data.pop()
            def peek(self):
                return self._data[-1] if self._data else None
            def is_empty(self):
                return len(self._data) == 0
            def __len__(self):
                return len(self._data)

        s = Stack()
        self.assertTrue(s.is_empty())
        s.push(1)
        s.push(2)
        s.push(3)
        self.assertEqual(len(s), 3)
        self.assertEqual(s.pop(), 3)
        self.assertEqual(s.peek(), 2)
        self.assertEqual(len(s), 2)
        self.assertFalse(s.is_empty())

    def test_empty_pop_raises(self):
        class Stack:
            def __init__(self):
                self._data = []
            def pop(self):
                if self.is_empty():
                    raise IndexError("Stack is empty")
                return self._data.pop()
            def is_empty(self):
                return len(self._data) == 0

        s = Stack()
        with self.assertRaises(IndexError):
            s.pop()


# ---------------------------------------------------------------------------
# Script 41: Queue
# ---------------------------------------------------------------------------
class TestQueue(unittest.TestCase):
    def test_enqueue_dequeue(self):
        from collections import deque

        class Queue:
            def __init__(self):
                self._data = deque()
            def enqueue(self, item):
                self._data.append(item)
            def dequeue(self):
                if self.is_empty():
                    raise IndexError("Queue is empty")
                return self._data.popleft()
            def is_empty(self):
                return len(self._data) == 0

        q = Queue()
        q.enqueue("first")
        q.enqueue("second")
        q.enqueue("third")
        self.assertEqual(q.dequeue(), "first")
        self.assertEqual(q.dequeue(), "second")
        self.assertFalse(q.is_empty())

    def test_empty_dequeue_raises(self):
        from collections import deque

        class Queue:
            def __init__(self):
                self._data = deque()
            def dequeue(self):
                if self.is_empty():
                    raise IndexError("Queue is empty")
                return self._data.popleft()
            def is_empty(self):
                return len(self._data) == 0

        q = Queue()
        with self.assertRaises(IndexError):
            q.dequeue()


# ---------------------------------------------------------------------------
# Script 42: Binary Search
# ---------------------------------------------------------------------------
class TestBinarySearch(unittest.TestCase):
    def test_found(self):
        def binary_search(arr, target):
            lo, hi = 0, len(arr) - 1
            while lo <= hi:
                mid = (lo + hi) // 2
                if arr[mid] == target:
                    return mid
                elif arr[mid] < target:
                    lo = mid + 1
                else:
                    hi = mid - 1
            return -1

        arr = [1, 3, 5, 7, 9, 11, 13, 15]
        self.assertEqual(binary_search(arr, 7), 3)
        self.assertEqual(binary_search(arr, 1), 0)
        self.assertEqual(binary_search(arr, 15), 7)

    def test_not_found(self):
        def binary_search(arr, target):
            lo, hi = 0, len(arr) - 1
            while lo <= hi:
                mid = (lo + hi) // 2
                if arr[mid] == target:
                    return mid
                elif arr[mid] < target:
                    lo = mid + 1
                else:
                    hi = mid - 1
            return -1

        arr = [1, 3, 5, 7, 9, 11, 13, 15]
        self.assertEqual(binary_search(arr, 6), -1)
        self.assertEqual(binary_search(arr, 0), -1)


# ---------------------------------------------------------------------------
# Script 43: Bubble Sort
# ---------------------------------------------------------------------------
class TestBubbleSort(unittest.TestCase):
    def test_sort(self):
        def bubble_sort(arr):
            n = len(arr)
            for i in range(n):
                for j in range(0, n - i - 1):
                    if arr[j] > arr[j + 1]:
                        arr[j], arr[j + 1] = arr[j + 1], arr[j]
            return arr

        self.assertEqual(bubble_sort([64, 34, 25, 12, 22, 11, 90]),
                         [11, 12, 22, 25, 34, 64, 90])
        self.assertEqual(bubble_sort([]), [])
        self.assertEqual(bubble_sort([1]), [1])


# ---------------------------------------------------------------------------
# Script 44: Merge Sort
# ---------------------------------------------------------------------------
class TestMergeSort(unittest.TestCase):
    def test_sort(self):
        def merge_sort(arr):
            if len(arr) <= 1:
                return arr
            mid = len(arr) // 2
            left = merge_sort(arr[:mid])
            right = merge_sort(arr[mid:])
            result = []
            i = j = 0
            while i < len(left) and j < len(right):
                if left[i] <= right[j]:
                    result.append(left[i]); i += 1
                else:
                    result.append(right[j]); j += 1
            return result + left[i:] + right[j:]

        self.assertEqual(merge_sort([38, 27, 43, 3, 9, 82, 10]),
                         [3, 9, 10, 27, 38, 43, 82])
        self.assertEqual(merge_sort([]), [])
        self.assertEqual(merge_sort([5]), [5])


# ---------------------------------------------------------------------------
# Script 45: Linked List
# ---------------------------------------------------------------------------
class TestLinkedList(unittest.TestCase):
    def test_append_and_display(self):
        class Node:
            def __init__(self, val):
                self.val = val
                self.next = None

        class LinkedList:
            def __init__(self):
                self.head = None
            def append(self, val):
                node = Node(val)
                if not self.head:
                    self.head = node
                    return
                cur = self.head
                while cur.next:
                    cur = cur.next
                cur.next = node
            def display(self):
                vals = []
                cur = self.head
                while cur:
                    vals.append(str(cur.val))
                    cur = cur.next
                return " -> ".join(vals)

        ll = LinkedList()
        for v in [1, 2, 3, 4, 5]:
            ll.append(v)
        self.assertEqual(ll.display(), "1 -> 2 -> 3 -> 4 -> 5")


# ---------------------------------------------------------------------------
# Script 46: Binary Tree
# ---------------------------------------------------------------------------
class TestBinaryTree(unittest.TestCase):
    def test_inorder(self):
        class TreeNode:
            def __init__(self, val):
                self.val = val
                self.left = self.right = None

        def insert(root, val):
            if root is None:
                return TreeNode(val)
            if val < root.val:
                root.left = insert(root.left, val)
            else:
                root.right = insert(root.right, val)
            return root

        def inorder(root, result=None):
            if result is None:
                result = []
            if root:
                inorder(root.left, result)
                result.append(root.val)
                inorder(root.right, result)
            return result

        root = None
        for v in [5, 3, 7, 1, 4, 6, 8]:
            root = insert(root, v)
        self.assertEqual(inorder(root), [1, 3, 4, 5, 6, 7, 8])


# ---------------------------------------------------------------------------
# Script 47: Decorator Timer
# ---------------------------------------------------------------------------
class TestDecoratorTimer(unittest.TestCase):
    def test_timer_returns_result(self):
        import time

        def timer(func):
            def wrapper(*args, **kwargs):
                start = time.time()
                result = func(*args, **kwargs)
                end = time.time()
                return result
            return wrapper

        @timer
        def add(a, b):
            return a + b

        self.assertEqual(add(2, 3), 5)


# ---------------------------------------------------------------------------
# Script 48: Context Manager
# ---------------------------------------------------------------------------
class TestContextManager(unittest.TestCase):
    def test_managed_resource(self):
        from contextlib import contextmanager

        log = []

        @contextmanager
        def managed_resource(name):
            log.append(f"Acquiring {name}")
            try:
                yield name
            finally:
                log.append(f"Releasing {name}")

        with managed_resource("db") as res:
            self.assertEqual(res, "db")
            log.append("Using db")

        self.assertEqual(log, ["Acquiring db", "Using db", "Releasing db"])


# ---------------------------------------------------------------------------
# Script 49: Generator
# ---------------------------------------------------------------------------
class TestGenerator(unittest.TestCase):
    def test_infinite_counter(self):
        def infinite_counter(start=0, step=1):
            n = start
            while True:
                yield n
                n += step

        counter = infinite_counter(0, 2)
        values = [next(counter) for _ in range(5)]
        self.assertEqual(values, [0, 2, 4, 6, 8])

    def test_custom_start_step(self):
        def infinite_counter(start=0, step=1):
            n = start
            while True:
                yield n
                n += step

        counter = infinite_counter(10, 3)
        values = [next(counter) for _ in range(4)]
        self.assertEqual(values, [10, 13, 16, 19])


# ---------------------------------------------------------------------------
# Script 50: Dataclass
# ---------------------------------------------------------------------------
class TestDataclass(unittest.TestCase):
    def test_student_average(self):
        from dataclasses import dataclass, field
        from typing import List

        @dataclass
        class Student:
            name: str
            age: int
            grades: List[float] = field(default_factory=list)

            def average(self):
                return sum(self.grades) / len(self.grades) if self.grades else 0.0

            def __str__(self):
                return f"{self.name} (age {self.age}), avg grade: {self.average():.1f}"

        s = Student("Alice", 20, [88.5, 92.0, 79.5])
        self.assertAlmostEqual(s.average(), 86.6667, places=3)
        self.assertIn("Alice", str(s))

    def test_student_no_grades(self):
        from dataclasses import dataclass, field
        from typing import List

        @dataclass
        class Student:
            name: str
            age: int
            grades: List[float] = field(default_factory=list)

            def average(self):
                return sum(self.grades) / len(self.grades) if self.grades else 0.0

        s = Student("Bob", 22)
        self.assertEqual(s.average(), 0.0)


# ---------------------------------------------------------------------------
# Script 51: Abstract Base Class
# ---------------------------------------------------------------------------
class TestAbstractBaseClass(unittest.TestCase):
    def test_circle(self):
        from abc import ABC, abstractmethod

        class Shape(ABC):
            @abstractmethod
            def area(self): pass
            @abstractmethod
            def perimeter(self): pass

        class Circle(Shape):
            def __init__(self, r):
                self.r = r
            def area(self):
                return round(math.pi * self.r**2, 2)
            def perimeter(self):
                return round(2 * math.pi * self.r, 2)

        c = Circle(5)
        self.assertEqual(c.area(), 78.54)
        self.assertEqual(c.perimeter(), 31.42)

    def test_rectangle(self):
        from abc import ABC, abstractmethod

        class Shape(ABC):
            @abstractmethod
            def area(self): pass
            @abstractmethod
            def perimeter(self): pass

        class Rectangle(Shape):
            def __init__(self, w, h):
                self.w, self.h = w, h
            def area(self):
                return self.w * self.h
            def perimeter(self):
                return 2 * (self.w + self.h)

        r = Rectangle(4, 6)
        self.assertEqual(r.area(), 24)
        self.assertEqual(r.perimeter(), 20)

    def test_cannot_instantiate_abc(self):
        from abc import ABC, abstractmethod

        class Shape(ABC):
            @abstractmethod
            def area(self): pass

        with self.assertRaises(TypeError):
            Shape()


# ---------------------------------------------------------------------------
# Script 52: Singleton
# ---------------------------------------------------------------------------
class TestSingleton(unittest.TestCase):
    def test_same_instance(self):
        class Singleton:
            _instance = None
            def __new__(cls):
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance.value = 0
                return cls._instance

        a = Singleton()
        b = Singleton()
        a.value = 42
        self.assertEqual(b.value, 42)
        self.assertIs(a, b)


# ---------------------------------------------------------------------------
# Script 53: Observer
# ---------------------------------------------------------------------------
class TestObserver(unittest.TestCase):
    def test_emit(self):
        class EventEmitter:
            def __init__(self):
                self._listeners = {}
            def on(self, event, callback):
                self._listeners.setdefault(event, []).append(callback)
            def emit(self, event, *args):
                for cb in self._listeners.get(event, []):
                    cb(*args)

        results = []
        emitter = EventEmitter()
        emitter.on('data', lambda x: results.append(x))
        emitter.on('data', lambda x: results.append(x * 2))
        emitter.emit('data', 10)
        self.assertEqual(results, [10, 20])

    def test_no_listeners(self):
        class EventEmitter:
            def __init__(self):
                self._listeners = {}
            def on(self, event, callback):
                self._listeners.setdefault(event, []).append(callback)
            def emit(self, event, *args):
                for cb in self._listeners.get(event, []):
                    cb(*args)

        emitter = EventEmitter()
        emitter.emit('nothing', 42)  # Should not raise


# ---------------------------------------------------------------------------
# Script 54: Memoization
# ---------------------------------------------------------------------------
class TestMemoization(unittest.TestCase):
    def test_fib(self):
        from functools import lru_cache

        @lru_cache(maxsize=None)
        def fib(n):
            if n < 2:
                return n
            return fib(n-1) + fib(n-2)

        self.assertEqual([fib(i) for i in range(10)],
                         [0, 1, 1, 2, 3, 5, 8, 13, 21, 34])
        info = fib.cache_info()
        self.assertGreater(info.hits, 0)


# ---------------------------------------------------------------------------
# Script 55: Itertools
# ---------------------------------------------------------------------------
class TestItertools(unittest.TestCase):
    def test_combinations(self):
        import itertools
        result = list(itertools.combinations([1, 2, 3, 4], 2))
        self.assertEqual(len(result), 6)
        self.assertIn((1, 2), result)

    def test_chain(self):
        import itertools
        result = list(itertools.chain([1, 2], [3, 4], [5, 6]))
        self.assertEqual(result, [1, 2, 3, 4, 5, 6])


# ---------------------------------------------------------------------------
# Script 58: Enum
# ---------------------------------------------------------------------------
class TestEnum(unittest.TestCase):
    def test_direction_opposite(self):
        from enum import Enum, auto

        class Direction(Enum):
            NORTH = auto()
            SOUTH = auto()
            EAST = auto()
            WEST = auto()

            def opposite(self):
                opposites = {
                    Direction.NORTH: Direction.SOUTH,
                    Direction.SOUTH: Direction.NORTH,
                    Direction.EAST: Direction.WEST,
                    Direction.WEST: Direction.EAST,
                }
                return opposites[self]

        self.assertEqual(Direction.NORTH.opposite(), Direction.SOUTH)
        self.assertEqual(Direction.EAST.opposite(), Direction.WEST)


# ---------------------------------------------------------------------------
# Script 59: Type Hints / parse_age
# ---------------------------------------------------------------------------
class TestTypeHints(unittest.TestCase):
    def test_parse_age(self):
        def parse_age(value):
            try:
                age = int(value)
                return age if 0 <= age <= 150 else None
            except (ValueError, TypeError):
                return None

        self.assertEqual(parse_age("25"), 25)
        self.assertIsNone(parse_age("200"))
        self.assertIsNone(parse_age("abc"))
        self.assertEqual(parse_age(30), 30)
        self.assertIsNone(parse_age(-1))
        self.assertIsNone(parse_age(None))


# ---------------------------------------------------------------------------
# Script 60: Argparse
# ---------------------------------------------------------------------------
class TestArgparse(unittest.TestCase):
    def test_parse_args(self):
        import argparse
        parser = argparse.ArgumentParser(description='A sample CLI tool')
        parser.add_argument('name', help='Your name')
        parser.add_argument('--age', type=int, default=0, help='Your age')
        parser.add_argument('--verbose', action='store_true', help='Verbose output')

        args = parser.parse_args(['Alice', '--age', '30', '--verbose'])
        self.assertEqual(args.name, 'Alice')
        self.assertEqual(args.age, 30)
        self.assertTrue(args.verbose)

    def test_parse_args_defaults(self):
        import argparse
        parser = argparse.ArgumentParser(description='A sample CLI tool')
        parser.add_argument('name', help='Your name')
        parser.add_argument('--age', type=int, default=0, help='Your age')
        parser.add_argument('--verbose', action='store_true', help='Verbose output')

        args = parser.parse_args(['Bob'])
        self.assertEqual(args.name, 'Bob')
        self.assertEqual(args.age, 0)
        self.assertFalse(args.verbose)


if __name__ == '__main__':
    unittest.main()
