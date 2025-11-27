import unittest
from unittest.mock import patch
from src import input_val

class TestPrompts(unittest.TestCase):

    def test_is_int(self):
        """Test the is_int function with valid and invalid inputs."""
        self.assertTrue(input_val.is_int("123"))
        self.assertTrue(input_val.is_int("-5"))
        self.assertTrue(input_val.is_int("0"))
        self.assertFalse(input_val.is_int("abc"))
        self.assertFalse(input_val.is_int("1.5"))
        self.assertFalse(input_val.is_int(""))

    @patch('builtins.input', return_value='Hello World')
    def test_read_string(self, mock_input):
        """Test read_string to ensure it returns the input value."""
        result = input_val.read_string("Enter something: ")
        mock_input.assert_called_once_with("Enter something: ")
        self.assertEqual(result, "Hello World")

    @patch('builtins.input', side_effect=['abc', '1.5', '42'])
    @patch('builtins.print')
    def test_read_integer_handles_invalid_input(self, mock_print, mock_input):
        """Test read_integer to ensure it re-prompts on invalid input."""
        result = input_val.read_integer("Enter a number: ")
        self.assertEqual(result, 42)
        #should be called 3 times: initial, for 'abc', for '1.5'
        self.assertEqual(mock_input.call_count, 3)
        # should print an error message twice
        self.assertEqual(mock_print.call_count, 2)
        mock_print.assert_called_with("Invalid input. Please enter a whole number.")

    @patch('builtins.input', side_effect=['-5', '101', '50'])
    @patch('builtins.print')
    def test_read_integer_range_handles_out_of_range(self, mock_print, mock_input):
        """Test read_integer_range for Boundary Value Analysis (BVA)."""
        prompt_text = "Enter weight (0-100): "
        min_val, max_val = 0, 100
        
        result = input_val.read_integer_range(prompt_text, min_val, max_val)
        
        self.assertEqual(result, 50)
        self.assertEqual(mock_input.call_count, 3)
        self.assertEqual(mock_print.call_count, 2)
        #check the error messages for out-of-range values
        mock_print.assert_any_call(f"Value out of range. Please enter a number between {min_val} and {max_val}.")

    @patch('builtins.input', side_effect=['0'])
    def test_read_integer_range_lower_boundary(self, mock_input):
        """Test read_integer_range with the minimum valid value."""
        result = input_val.read_integer_range("Enter: ", 0, 100)
        self.assertEqual(result, 0)

    @patch('builtins.input', side_effect=['100'])
    def test_read_integer_range_upper_boundary(self, mock_input):
        """Test read_integer_range with the maximum valid value."""
        result = input_val.read_integer_range("Enter: ", 0, 100)
        self.assertEqual(result, 100)
