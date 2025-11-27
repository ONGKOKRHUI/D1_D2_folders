import unittest
from datetime import date

from src.models.course import Course
from src.models.assignment import Assignment

class TestCourse(unittest.TestCase):

    def setUp(self):
        """Create a sample course for testing."""
        self.course = Course("CS101", "Introduction to Computer Science")

    def test_course_initialization(self):
        """Test the constructor and properties of the Course class."""
        self.assertEqual(self.course.code, "CS101")
        self.assertEqual(self.course.name, "Introduction to Computer Science")
        self.assertEqual(self.course.assignments, [])

    def test_add_assignment(self):
        """Test adding an assignment to the course."""
        assignment1 = Assignment("Homework 1", 10, date(2023, 10, 20))
        self.course.add_assignment(assignment1)
        self.assertEqual(len(self.course.assignments), 1)
        self.assertIn(assignment1, self.course.assignments)
        
        assignment2 = Assignment("Midterm", 30, date(2023, 11, 15))
        self.course.add_assignment(assignment2)
        self.assertEqual(len(self.course.assignments), 2)
        self.assertIn(assignment2, self.course.assignments)

    def test_str_representation_no_assignments(self):
        """Test the string representation of a course with no assignments."""
        expected_str = "\n--- CS101: Introduction to Computer Science ---"
        self.assertEqual(str(self.course), expected_str)

    def test_str_representation_with_assignments(self):
        """Test the string representation of a course with multiple assignments."""
        # Assignments are added out of order to test sorting
        asm1 = Assignment("Homework 1", 10, date(2023, 10, 30))
        asm2 = Assignment("Final Project", 40, date(2023, 12, 10))
        asm3 = Assignment("Midterm", 25, date(2023, 11, 5))
        
        self.course.add_assignment(asm1)
        self.course.add_assignment(asm2)
        self.course.add_assignment(asm3)

        # Expected output should be sorted by due date
        expected_header = "\n--- CS101: Introduction to Computer Science ---"
        expected_output = "\n".join([expected_header, str(asm1), str(asm3), str(asm2)])
        
        self.assertEqual(str(self.course), expected_output)

