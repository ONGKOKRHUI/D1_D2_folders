import unittest
from datetime import date, timedelta
from unittest.mock import patch

# Assuming the project structure allows this import
from src.models.assignment import Assignment
from src.models.task import Task

class TestAssignment(unittest.TestCase):

    def setUp(self):
        """Create a sample assignment for testing."""
        self.due_date = date.today() + timedelta(days=10)
        self.assignment = Assignment("Project 1", 30, self.due_date)

    def test_assignment_initialization(self):
        """Test the constructor and properties of the Assignment class."""
        self.assertEqual(self.assignment.title, "Project 1")
        self.assertEqual(self.assignment.weight, 30)
        self.assertEqual(self.assignment.due_date, self.due_date)
        self.assertEqual(self.assignment.tasks, [])

    def test_add_task(self):
        """Test adding a task by description."""
        self.assignment.add_task("Initial research")
        self.assertEqual(len(self.assignment.tasks), 1)
        self.assertIsInstance(self.assignment.tasks[0], Task)
        self.assertEqual(self.assignment.tasks[0].description, "Initial research")

    def test_add_task_object(self):
        """Test adding a pre-made Task object."""
        task = Task("Write proposal")
        self.assignment.add_task_object(task)
        self.assertEqual(len(self.assignment.tasks), 1)
        self.assertIs(self.assignment.tasks[0], task)

    def test_get_progress_no_tasks(self):
        """Test progress calculation when there are no tasks."""
        self.assertEqual(self.assignment.get_progress(), 0)

    def test_get_progress_with_tasks(self):
        """Test progress calculation with a mix of complete and incomplete tasks."""
        self.assignment.add_task("Task 1")
        self.assignment.add_task("Task 2")
        self.assignment.add_task("Task 3")
        self.assignment.add_task("Task 4")
        self.assignment.tasks[0].toggle_status()  # Complete Task 1
        self.assignment.tasks[2].toggle_status()  # Complete Task 3
        # 2 out of 4 tasks are complete
        self.assertEqual(self.assignment.get_progress(), 50.0)

    def test_get_progress_all_tasks_complete(self):
        """Test progress calculation when all tasks are complete."""
        self.assignment.add_task("Task A")
        self.assignment.add_task("Task B")
        self.assignment.tasks[0].toggle_status()
        self.assignment.tasks[1].toggle_status()
        self.assertEqual(self.assignment.get_progress(), 100.0)

    def test_str_representation_incomplete(self):
        """Test the string representation of an incomplete assignment."""
        self.assignment.add_task("Do it")
        expected_due_str = self.due_date.strftime('%Y-%m-%d')
        expected_str = f"[ ] {self.assignment.title} - Due: {expected_due_str} [Weight: {self.assignment.weight}%]\n    - [ ] Do it"
        self.assertEqual(str(self.assignment), expected_str)

    def test_str_representation_complete(self):
        """Test the string representation of a fully completed assignment."""
        self.assignment.add_task("Done")
        self.assignment.tasks[0].toggle_status()
        expected_due_str = self.due_date.strftime('%Y-%m-%d')
        expected_str = f"[x] {self.assignment.title} - Due: {expected_due_str} [Weight: {self.assignment.weight}%]\n    - [x] Done"
        self.assertEqual(str(self.assignment), expected_str)
