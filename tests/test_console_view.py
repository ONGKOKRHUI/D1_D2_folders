import unittest
from unittest.mock import patch

from src.console_view import ConsoleUI
from src.academic_manager import AcademicManager
from src.data_handler import DataHandler
from src.models.course import Course
from src.models.assignment import Assignment
from src.models.task import Task


TEST_DATA_FILE = 'data/test_course_data.json'

class TestConsoleUI(unittest.TestCase):
    """A test suite for the ConsoleUI class, using a real AcademicManager and DataHandler."""

    def setUp(self):
        """Set up a fresh UI, a real manager, and a real persistence service using a test file."""
        self.persistence_service = DataHandler(TEST_DATA_FILE)
        self.manager = AcademicManager(self.persistence_service)
        self.ui = ConsoleUI(self.manager)

        self.course1 = self.manager.add_course("CS101", "Intro to CS")
        self.assignment1 = self.manager.add_assignment_to_course("CS101", "Homework 1", 20, 10) # Due in 10 days
        self.task1 = Task("Write test cases")
        self.assignment1.add_task_object(self.task1)
        self.course2 = self.manager.add_course("MA202", "Calculus II") # Course with no assignments
            

    def test_process_main_menu_invalid_choice(self):
        """Test that an invalid menu choice doesn't crash."""
        # Process a choice outside the valid range
        initial_screen = self.ui.get_current_screen()
        self.ui._process_main_menu_choice(99)
        # Screen should remain unchanged after invalid choice
        self.assertEqual(self.ui.get_current_screen(), initial_screen)

    def test_navigation_to_view_all(self):
        """Test main menu choice '1' transitions to the VIEW ALL screen."""
        self.ui._process_main_menu_choice(1)
        self.assertEqual(self.ui.get_current_screen(), "VIEW ALL")

    @patch('builtins.input', side_effect=['code', 'name'])
    def test_navigation_to_add_course(self, mock_input):
        """Test main menu choice '2' transitions to the ADD COURSE screen."""
        self.ui._process_main_menu_choice(2)
        self.assertEqual(self.ui.get_current_screen(), "ADD COURSE")

    @patch('builtins.input', return_value='nonexistent_course')
    def test_navigation_to_add_assignment(self, mock_input):
        """Test main menu choice '3' transitions to the ADD ASSIGNMENT screen."""
        self.ui._process_main_menu_choice(3)
        self.assertEqual(self.ui.get_current_screen(), "ADD ASSIGNMENT")

    @patch('builtins.input', return_value='nonexistent_course')
    def test_navigation_to_update_status(self, mock_input):
        """Test main menu choice '4' transitions to the UPDATE STATUS screen."""
        self.ui._process_main_menu_choice(4)
        self.assertEqual(self.ui.get_current_screen(), "UPDATE STATUS")

    @patch('builtins.input', return_value='7')
    def test_navigation_to_filter_by_deadline(self, mock_input):
        """Test main menu choice '5' transitions to the FILTER BY DEADLINE screen."""
        self.ui._process_main_menu_choice(5)
        self.assertEqual(self.ui.get_current_screen(), "FILTER BY DEADLINE")

    def test_navigation_to_display_by_criticality(self):
        """Test main menu choice '6' transitions to the DISPLAY BY CRITICALITY screen."""
        self.ui._process_main_menu_choice(6)
        self.assertEqual(self.ui.get_current_screen(), "DISPLAY BY CRITICALITY")

    def test_navigation_to_quit(self):
        """Test main menu choice '7' transitions to the QUIT screen."""
        self.ui._process_main_menu_choice(7)
        self.assertEqual(self.ui.get_current_screen(), "QUIT")

    def test_view_all_with_data(self):
        """Test that _view_all executes without error when data exists."""
        # Simply verify it doesn't crash and manager has expected courses
        self.ui._view_all()
        courses = self.manager.get_all_courses_sorted()
        self.assertEqual(len(courses), 2)
        self.assertIsNotNone(self.manager.find_course("CS101"))
        self.assertIsNotNone(self.manager.find_course("MA202"))

    @patch('builtins.input', side_effect=['PY201', 'Python Basics'])
    def test_add_course_success(self, mock_input):
        """Test the successful creation of a new course."""
        initial_course_count = len(self.manager.get_all_courses_sorted())
        self.ui._add_course()
        self.assertEqual(len(self.manager.get_all_courses_sorted()), initial_course_count + 1)
        self.assertIsNotNone(self.manager.find_course("PY201"))
        new_course = self.manager.find_course("PY201")
        self.assertEqual(new_course.name, "Python Basics")

    @patch('builtins.input', side_effect=['CS101', 'Final Project', '50', '30', 'Task 1', 'done'])
    def test_add_assignment_success(self, mock_input):
        """Test the successful creation of a new assignment."""
        initial_assignment_count = len(self.manager.find_course("CS101").assignments)
        self.ui._add_assignment()
        course = self.manager.find_course("CS101")
        self.assertEqual(len(course.assignments), initial_assignment_count + 1)
        new_assignment = course.assignments[-1]
        self.assertEqual(new_assignment.title, "Final Project")
        self.assertEqual(new_assignment.weight, 50)
        self.assertEqual(len(new_assignment.tasks), 1)

    @patch('builtins.input', side_effect=['CS101', '1', '1'])
    def test_update_status_success(self, mock_input):
        """Test successfully toggling a task's status."""
        self.assertFalse(self.task1.completed) # Ensure it's initially incomplete
        self.ui._update_status()
        self.assertTrue(self.task1.completed) # Check if the status was toggled

    @patch('builtins.input', return_value='5')
    def test_filter_by_deadline(self, mock_input):
        """Test filtering deadlines when no assignments are due."""
        self.ui._filter_by_deadline()
        # Verify the method completes and returns to main screen
        self.assertEqual(self.ui.get_current_screen(), "MAIN MENU")
        
    def test_display_by_criticality(self):
        """Test displaying criticality when no assignments exist."""
        manager_no_asm = AcademicManager(self.persistence_service)
        manager_no_asm.add_course("PHY101", "Physics")
        ui_no_asm = ConsoleUI(manager_no_asm)
        ui_no_asm._display_by_criticality()
        self.assertEqual(ui_no_asm.get_current_screen(), "MAIN MENU")