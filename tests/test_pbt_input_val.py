import unittest
import builtins
import math
from unittest.mock import patch
from hypothesis import given, strategies as st, settings, HealthCheck, assume

from src.input_val import is_int, read_string, read_integer, read_integer_range


class TestInputValidationInvariants(unittest.TestCase):
    """
    Validates the properties of the input validation logic using property-based testing.
    """

    # ----------------------------
    # Property-based tests for is_int()
    # ----------------------------

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(val=st.integers())
    def test_property_is_int_accepts_valid_integer_strings(self, val):
        """Property: is_int must return True for any string from a valid integer."""
        int_string = str(val)
        self.assertTrue(is_int(int_string))

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(val=st.text())
    def test_property_is_int_rejects_invalid_strings(self, val):
        """Property: is_int must return False for any string not representing an integer."""
        try:
            int(val)
            is_actually_int = True
        except ValueError:
            is_actually_int = False
        assume(not is_actually_int)
        self.assertFalse(is_int(val))

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(val=st.floats(allow_nan=False, allow_infinity=False))
    def test_property_is_int_rejects_float_strings(self, val):
        """Property: is_int must return False for strings representing floats."""
        assume(math.isfinite(val))
        float_string = str(val)
        assume('.' in float_string)  # skip integers written as floats like "1.0"
        self.assertFalse(is_int(float_string))

    # ----------------------------
    # Tests for read_string()
    # ----------------------------

    @given(st.text())
    def test_read_string(self, val):
        """read_string should return whatever input() returns."""
        with patch.object(builtins, "input", lambda _: val):
            result = read_string("Enter something: ")
            self.assertEqual(result, val)

    # ----------------------------
    # Tests for read_integer()
    # ----------------------------

    @given(st.integers())
    def test_read_integer_valid(self, val):
        """read_integer should return the integer if input is valid."""
        with patch.object(builtins, "input", lambda _: str(val)):
            result = read_integer("Enter integer: ")
            self.assertEqual(result, val)

    def test_read_integer_invalid_then_valid(self):
        """read_integer should re-prompt until a valid integer is given."""
        inputs = iter(["abc", "12"])
        with patch.object(builtins, "input", lambda _: next(inputs)):
            result = read_integer("Enter integer: ")
            self.assertEqual(result, 12)

    # ----------------------------
    # Tests for read_integer_range()
    # ----------------------------

    @given(st.integers(min_value=0, max_value=100))
    def test_read_integer_range_valid(self, val):
        """read_integer_range should accept integers within range."""
        with patch.object(builtins, "input", lambda _: str(val)):
            result = read_integer_range("Enter value: ", 0, 100)
            self.assertTrue(0 <= result <= 100)

    def test_read_integer_range_out_of_range(self):
        """read_integer_range should reject out-of-range values and re-prompt."""
        inputs = iter(["-5", "150", "50"])
        with patch.object(builtins, "input", lambda _: next(inputs)):
            result = read_integer_range("Enter value: ", 0, 100)
            self.assertEqual(result, 50)
