"""Tests for scripts 01-10."""
import subprocess
import sys
import os

SCRIPTS_DIR = os.path.join(os.path.dirname(__file__), '..', 'scripts')


def run_script(name):
    """Run a script and return its stdout."""
    path = os.path.join(SCRIPTS_DIR, name)
    result = subprocess.run(
        [sys.executable, path],
        capture_output=True,
        text=True,
        timeout=10,
    )
    assert result.returncode == 0, f"{name} failed: {result.stderr}"
    return result.stdout


# --- Script 01: Hello World ---

def test_hello_world():
    output = run_script('01_hello_world.py')
    assert output.strip() == "Hello, World!"


# --- Script 02: Fibonacci ---

def test_fibonacci_output():
    output = run_script('02_fibonacci.py')
    numbers = list(map(int, output.strip().split()))
    assert numbers == [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377]


def test_fibonacci_count():
    output = run_script('02_fibonacci.py')
    numbers = output.strip().split()
    assert len(numbers) == 15


# --- Script 03: Factorial ---

def test_factorial_of_10():
    output = run_script('03_factorial.py')
    assert output.strip() == "3628800"


# --- Script 04: Prime Checker ---

def test_primes_up_to_50():
    output = run_script('04_prime_checker.py')
    expected = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]
    # Output is a printed list like "[2, 3, 5, ...]"
    import ast
    result = ast.literal_eval(output.strip())
    assert result == expected


# --- Script 05: FizzBuzz ---

def test_fizzbuzz_length():
    output = run_script('05_fizzbuzz.py')
    lines = output.strip().split('\n')
    assert len(lines) == 100


def test_fizzbuzz_specific_values():
    output = run_script('05_fizzbuzz.py')
    lines = output.strip().split('\n')
    assert lines[0] == '1'
    assert lines[2] == 'Fizz'       # i=3
    assert lines[4] == 'Buzz'       # i=5
    assert lines[14] == 'FizzBuzz'  # i=15
    assert lines[99] == 'Buzz'      # i=100


# --- Script 06: Calculator ---

def test_calculator():
    output = run_script('06_calculator.py')
    lines = output.strip().split('\n')
    assert lines[0] == '15'
    assert lines[1] == '5.0'


# --- Script 07: Temperature Converter ---

def test_celsius_to_fahrenheit():
    output = run_script('07_temperature_converter.py')
    lines = output.strip().split('\n')
    assert float(lines[0]) == 212.0


def test_fahrenheit_to_celsius():
    output = run_script('07_temperature_converter.py')
    lines = output.strip().split('\n')
    assert float(lines[1]) == 100.0


# --- Script 08: Palindrome ---

def test_palindrome():
    output = run_script('08_palindrome.py')
    lines = output.strip().split('\n')
    assert lines[0] == 'True'
    assert lines[1] == 'True'


# --- Script 09: Count Vowels ---

def test_count_vowels():
    output = run_script('09_count_vowels.py')
    assert output.strip() == '3'


# --- Script 10: Caesar Cipher ---

def test_caesar_cipher_encrypt():
    output = run_script('10_caesar_cipher.py')
    lines = output.strip().split('\n')
    assert lines[0] == 'Khoor Zruog'


def test_caesar_cipher_decrypt():
    output = run_script('10_caesar_cipher.py')
    lines = output.strip().split('\n')
    assert lines[1] == 'Hello World'
