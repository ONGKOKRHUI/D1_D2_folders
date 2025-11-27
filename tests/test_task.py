import unittest
from src.models.task import Task

class TestTask(unittest.TestCase):

    def test_task_initialization_default(self):
        """Test that a new task is initialized as incomplete by default."""
        task = Task("Write unit tests")
        self.assertEqual(task.description, "Write unit tests")
        self.assertFalse(task.completed)

    def test_task_initialization_completed(self):
        """Test that a task can be initialized as already completed."""
        task = Task("Initial commit", completed=True)
        self.assertEqual(task.description, "Initial commit")
        self.assertTrue(task.completed)

    def test_toggle_status(self):
        """Test that toggling the status inverts the 'completed' state."""
        task = Task("A task")
        # Initially False
        self.assertFalse(task.completed)
        
        # Toggle 1: False -> True
        task.toggle_status()
        self.assertTrue(task.completed)
        
        # Toggle 2: True -> False
        task.toggle_status()
        self.assertFalse(task.completed)

    def test_str_representation_incomplete(self):
        """Test the string format for an incomplete task."""
        task = Task("Incomplete task")
        self.assertEqual(str(task), "[ ] Incomplete task")

    def test_str_representation_complete(self):
        """Test the string format for a completed task."""
        task = Task("Completed task", completed=True)
        self.assertEqual(str(task), "[x] Completed task")
