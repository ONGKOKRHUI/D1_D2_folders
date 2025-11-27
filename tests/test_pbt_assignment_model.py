import unittest
from datetime import date, timedelta

from hypothesis import given, strategies as st, settings, HealthCheck
from src.models.assignment import Assignment
from src.models.task import Task

# --- Custom Hypothesis Strategies ---

# Strategy to generate a single Task object
@st.composite
def tasks_strategy(draw):
    description = draw(st.text(min_size=1, max_size=50))
    completed = draw(st.booleans())
    return Task(description, completed)

# Strategy to generate just a list of tasks
tasks_list_strategy = st.lists(tasks_strategy(), max_size=20)

# Strategy to generate a base Assignment (no tasks)
assignment_base_strategy = st.builds(
    Assignment,
    title=st.text(min_size=1),
    weight=st.integers(0, 100),
    # Generate due dates from 1 year in the past to 1 year in the future
    due_date=st.dates().map(lambda d: date.today() + timedelta(days=d.day - 15))
)

class TestAssignmentModelInvariants(unittest.TestCase):
    """Validates the properties of the Assignment model."""

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        title=st.text(min_size=1),
        weight=st.integers(0, 100),
        days_offset=st.integers(-365, 365)
    )
    def test_property_days_remaining_is_accurate(self, title, weight, days_offset):
        """Property: days_remaining must == the offset from today's date."""
        due_date = date.today() + timedelta(days=days_offset)
        assignment = Assignment(title, weight, due_date)
        
        # This property directly tests the calculation
        self.assertEqual(assignment.days_remaining, days_offset)

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(assignment=assignment_base_strategy)
    def test_property_get_progress_no_tasks(self, assignment):
        """Property: An assignment with zero tasks must have 0 progress."""
        self.assertEqual(len(assignment.tasks), 0)
        self.assertEqual(assignment.get_progress(), 0)
        self.assertIn("[ ]", str(assignment)) # Marker should be empty

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(
        assignment=assignment_base_strategy,
        tasks=tasks_list_strategy
    )
    def test_property_get_progress_with_tasks(self, assignment, tasks):
        """Property: get_progress must be the exact % of completed tasks."""
        if not tasks:
            # If no tasks, it's the "no_tasks" test case
            self.assertEqual(assignment.get_progress(), 0)
            return
            
        # Manually calculate expected progress
        completed_count = 0
        for task in tasks:
            assignment.add_task_object(task)
            if task.completed:
                completed_count += 1
        
        expected_progress = (completed_count / len(tasks)) * 100
        self.assertAlmostEqual(assignment.get_progress(), expected_progress)
        
        # Test the __str__ marker property
        assignment_str = str(assignment)
        if expected_progress == 100:
            self.assertIn("[x]", assignment_str)
        else:
            self.assertIn("[ ]", assignment_str)