import unittest
from unittest.mock import patch, Mock
from datetime import date, timedelta

from src.academic_manager import AcademicManager
from src.models.course import Course
from src.models.assignment import Assignment

class TestAcademicManager(unittest.TestCase):

    def setUp(self):
        """Set up a fresh academic manager with a mock persistence service for each test."""
        self.mock_persistence_service = Mock()
        self.manager = AcademicManager(self.mock_persistence_service)

    def test_add_course_successfully(self):
        """Test adding a new course with a unique code."""
        new_course = self.manager.add_course("MA202", "Calculus II")
        self.assertIsNotNone(new_course)
        self.assertEqual(new_course.code, "MA202")
        self.assertIn(new_course, self.manager.get_all_courses_sorted())

    def test_add_existing_course_fails(self):
        """Test that adding a course with a duplicate code fails."""
        self.manager.add_course("CS101", "A different CS intro")
        existing_course = self.manager.add_course("CS101", "A different CS intro")
        self.assertIsNone(existing_course)
        # Ensure only one CS101 course exists
        cs101_courses = [c for c in self.manager._courses if c.code == "CS101"]
        self.assertEqual(len(cs101_courses), 1)

    def test_find_course_case_insensitive(self):
        """Test finding a course using a different case for the code."""
        self.manager.add_course("CS101", "Intro to CS")
        found_course = self.manager.find_course("cs101")
        self.assertIsNotNone(found_course)
        self.assertEqual(found_course.code, "CS101")

    def test_find_nonexistent_course(self):
        """Test that finding a non-existent course returns None."""
        found_course = self.manager.find_course("EE303")
        self.assertIsNone(found_course)

    def test_get_all_courses_sorted(self):
        """Test that courses are returned in sorted order by code."""
        self.manager.add_course("PY201", "Python Programming")
        self.manager.add_course("CS101", "Intro to CS")
        self.manager.add_course("DS303", "Data Science")
        sorted_courses = self.manager.get_all_courses_sorted()
        self.assertEqual(sorted_courses[0].code, "CS101")
        self.assertEqual(sorted_courses[1].code, "DS303")
        self.assertEqual(sorted_courses[2].code, "PY201")

    def test_add_assignment_to_course_successfully(self):
        """Test adding a new assignment to an existing course."""
        self.manager.add_course("CS101", "Intro to CS")
        assignment = self.manager.add_assignment_to_course("CS101", "Midterm Project", 40, 30)
        self.assertIsNotNone(assignment)
        course = self.manager.find_course("CS101")
        self.assertIn(assignment, course.assignments)

    def test_add_assignment_to_nonexistent_course(self):
        """Test that adding an assignment to a non-existent course fails."""
        assignment = self.manager.add_assignment_to_course("EE303", "Lab 1", 15, 20)
        self.assertIsNone(assignment)

    def test_load_all_data(self):
        """Test that data is loaded from the persistence service."""
        course = Course("LOAD101", "Loaded Course")
        self.mock_persistence_service.load.return_value = [course]
        self.manager.load_all_data()
        self.assertEqual(len(self.manager._courses), 1)
        self.assertEqual(self.manager._courses[0].code, "LOAD101")
        self.mock_persistence_service.load.assert_called_once()

    def test_save_all_data(self):
        """Test that data is saved via the persistence service."""
        self.manager.add_course("CS101", "Intro to CS")
        self.manager.save_all_data()
        self.mock_persistence_service.save.assert_called_once_with(self.manager._courses)

