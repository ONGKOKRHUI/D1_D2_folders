import unittest
from hypothesis import given, strategies as st, settings, HealthCheck
from src.models.task import Task

class TestTaskModelInvariants(unittest.TestCase):
    """Validates the properties of the Task model."""

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(desc=st.text(min_size=1, max_size=100))
    def test_property_initialization_defaults(self, desc):
        """Property: A new task (default) is always incomplete."""
        task = Task(desc)
        self.assertEqual(task.description, desc)
        self.assertFalse(task.completed)

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(desc=st.text(), start_state=st.booleans())
    def test_property_toggle_status_inverts_state(self, desc, start_state):
        """Property: toggle_status() must always invert the completed state."""
        task = Task(desc, start_state)
        self.assertEqual(task.completed, start_state)
        
        # Toggle once
        task.toggle_status()
        self.assertEqual(task.completed, not start_state)
        
        # Toggle back
        task.toggle_status()
        self.assertEqual(task.completed, start_state)

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(desc=st.text(min_size=1, max_size=50))
    def test_property_str_format(self, desc):
        """Property: The __str__ output must correctly reflect the state."""
        task_incomplete = Task(desc, False)
        self.assertEqual(str(task_incomplete), f"[ ] {desc}")
        
        task_complete = Task(desc, True)
        self.assertEqual(str(task_complete), f"[x] {desc}")