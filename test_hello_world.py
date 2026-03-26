import subprocess
import sys


def test_hello_world_output():
    """Test that hello_world.py prints 'Hello, World!' to stdout."""
    result = subprocess.run(
        [sys.executable, "hello_world.py"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert result.stdout.strip() == "Hello, World!"


def test_hello_world_no_errors():
    """Test that hello_world.py produces no stderr output."""
    result = subprocess.run(
        [sys.executable, "hello_world.py"],
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    assert result.stderr == ""
