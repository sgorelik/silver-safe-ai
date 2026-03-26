"""Comprehensive unit tests for the hello_world utility module."""

import runpy
import subprocess
import sys

import pytest

from hello_world import greet


# ---------------------------------------------------------------------------
# Happy path tests
# ---------------------------------------------------------------------------


class TestGreetHappyPath:
    """Tests for standard, expected inputs."""

    def test_greet_default_returns_hello_world(self):
        """Calling greet() with no arguments returns the default greeting."""
        assert greet() == "Hello, World!"

    def test_greet_with_name(self):
        """Calling greet('Alice') returns a personalised greeting."""
        assert greet("Alice") == "Hello, Alice!"

    def test_greet_with_different_name(self):
        """Calling greet('Bob') returns the correct greeting."""
        assert greet("Bob") == "Hello, Bob!"

    def test_greet_with_single_character_name(self):
        """A single-character name is a valid input."""
        assert greet("A") == "Hello, A!"

    def test_greet_with_name_containing_spaces(self):
        """Names with spaces are handled correctly."""
        assert greet("John Doe") == "Hello, John Doe!"

    def test_greet_with_name_containing_special_characters(self):
        """Names with special characters are handled correctly."""
        assert greet("O'Brien") == "Hello, O'Brien!"

    def test_greet_with_unicode_name(self):
        """Unicode characters in names are handled correctly."""
        assert greet("José") == "Hello, José!"

    def test_greet_with_numeric_string(self):
        """A numeric string is a valid name argument."""
        assert greet("42") == "Hello, 42!"


# ---------------------------------------------------------------------------
# Edge case tests
# ---------------------------------------------------------------------------


class TestGreetEdgeCases:
    """Tests for boundary and edge-case inputs."""

    def test_greet_with_none_returns_default(self):
        """Passing None explicitly returns the default greeting."""
        assert greet(None) == "Hello, World!"

    def test_greet_with_empty_string_returns_default(self):
        """An empty string falls back to the default greeting."""
        assert greet("") == "Hello, World!"

    def test_greet_with_whitespace_only_name(self):
        """A whitespace-only string is treated as a valid (non-empty) name."""
        assert greet(" ") == "Hello,  !"

    def test_greet_at_max_length_boundary(self):
        """A name exactly 256 characters long is accepted."""
        long_name = "a" * 256
        assert greet(long_name) == f"Hello, {long_name}!"

    def test_greet_exceeds_max_length(self):
        """A name longer than 256 characters raises ValueError."""
        long_name = "a" * 257
        with pytest.raises(ValueError, match="name must not exceed 256 characters"):
            greet(long_name)


# ---------------------------------------------------------------------------
# Error handling / invalid argument tests
# ---------------------------------------------------------------------------


class TestGreetErrorHandling:
    """Tests that verify proper errors are raised for invalid arguments."""

    def test_greet_with_integer_raises_type_error(self):
        """Passing an integer raises TypeError."""
        with pytest.raises(TypeError, match="name must be a string or None, got int"):
            greet(123)

    def test_greet_with_float_raises_type_error(self):
        """Passing a float raises TypeError."""
        with pytest.raises(TypeError, match="name must be a string or None, got float"):
            greet(3.14)

    def test_greet_with_boolean_raises_type_error(self):
        """Passing a boolean raises TypeError."""
        with pytest.raises(TypeError, match="name must be a string or None, got bool"):
            greet(True)

    def test_greet_with_list_raises_type_error(self):
        """Passing a list raises TypeError."""
        with pytest.raises(TypeError, match="name must be a string or None, got list"):
            greet(["Alice"])

    def test_greet_with_dict_raises_type_error(self):
        """Passing a dict raises TypeError."""
        with pytest.raises(TypeError, match="name must be a string or None, got dict"):
            greet({"name": "Alice"})


# ---------------------------------------------------------------------------
# Script execution tests (backward compatibility with DRAFT-002)
# ---------------------------------------------------------------------------


class TestHelloWorldScript:
    """Tests that verify the module works as a standalone script."""

    def test_script_output(self):
        """Running hello_world.py prints 'Hello, World!' to stdout."""
        result = subprocess.run(
            [sys.executable, "hello_world.py"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert result.stdout.strip() == "Hello, World!"

    def test_script_no_errors(self):
        """Running hello_world.py produces no stderr output."""
        result = subprocess.run(
            [sys.executable, "hello_world.py"],
            capture_output=True,
            text=True,
        )
        assert result.returncode == 0
        assert result.stderr == ""

    def test_main_guard(self, capsys):
        """Executing hello_world as __main__ prints the default greeting."""
        runpy.run_module("hello_world", run_name="__main__")
        captured = capsys.readouterr()
        assert captured.out.strip() == "Hello, World!"
