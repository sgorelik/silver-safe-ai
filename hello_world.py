"""Utility module for generating greeting messages."""


def greet(name=None):
    """Generate a greeting message for the given name.

    Args:
        name: The name to greet. If None or empty string, returns a generic
              greeting. Must be a string if provided.

    Returns:
        A greeting string in the format "Hello, <name>!" or "Hello, World!"
        if no name is provided.

    Raises:
        TypeError: If name is not a string or None.
        ValueError: If name exceeds 256 characters.
    """
    if name is not None and not isinstance(name, str):
        raise TypeError(f"name must be a string or None, got {type(name).__name__}")

    if isinstance(name, str) and len(name) > 256:
        raise ValueError("name must not exceed 256 characters")

    if not name:
        return "Hello, World!"

    return f"Hello, {name}!"


if __name__ == "__main__":
    print(greet())
