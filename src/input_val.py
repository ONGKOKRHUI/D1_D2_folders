"""
Author: Ong Kok Rhui
Description: Handles validated user input from the console.
This is kept separate to be easily testable and reusable.
"""

def is_int(val):
    """Verify if a value is a valid integer."""
    try:
        int(val)
        return True
    except ValueError:
        return False

def read_string(prompt):
    """Read a string value from the user."""
    return input(prompt)

def read_integer(prompt):
    """Read an integer value, re-prompting until valid."""
    line = read_string(prompt)
    while not is_int(line):
        print("Invalid input. Please enter a whole number.")
        line = read_string(prompt)
    return int(line)

def read_integer_range(prompt, min_val, max_val):
    """Read an integer value within a specific range."""
    num = read_integer(prompt)
    while not (min_val <= num <= max_val):
        print(f"Value out of range. Please enter a number between {min_val} and {max_val}.")
        num = read_integer(prompt)
    return num