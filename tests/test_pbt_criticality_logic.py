import unittest
from datetime import date, timedelta

from hypothesis import given, strategies as st, settings, HealthCheck, assume

from src.models.task import Task
from src.models.assignment import Assignment
from src.logic.criticality_analyzer import calculate_criticality

# --- Custom Hypothesis Strategies ---

# Strategy to generate a single Task object
# It can be either completed or not.
@st.composite
def tasks_strategy(draw):
    description = draw(st.text(min_size=1, max_size=50))
    completed = draw(st.booleans())
    return Task(description, completed)

# Strategy to generate a single Assignment object
# This strategy combines simpler strategies to build a complex object.
@st.composite
def assignments_strategy(draw):
    title = draw(st.text(min_size=1, max_size=50))
    weight = draw(st.integers(min_value=0, max_value=100))
    
    # Generate due dates from 1 year in the past to 1 year in the future
    days_offset = draw(st.integers(min_value=-365, max_value=365))
    due_date = date.today() + timedelta(days=days_offset)
    
    assignment = Assignment(title, weight, due_date)
    
    # An assignment can have between 0 and 10 tasks
    tasks = draw(st.lists(tasks_strategy(), max_size=10))
    for task in tasks:
        assignment.add_task_object(task)
        
    return assignment

# --- Targeted Strategies for Specific Test Cases ---

@st.composite
def urgent_assignment_strategy(draw):
    """Generate assignments with days_remaining <= 7."""
    title = draw(st.text(min_size=1, max_size=50))
    weight = draw(st.integers(min_value=0, max_value=100))
    days_offset = draw(st.integers(min_value=-365, max_value=7))  # Urgent only
    due_date = date.today() + timedelta(days=days_offset)
    
    assignment = Assignment(title, weight, due_date)
    tasks = draw(st.lists(tasks_strategy(), min_size=1, max_size=10))
    for task in tasks:
        assignment.add_task_object(task)
    
    return assignment

@st.composite
def moderately_urgent_assignment_strategy(draw):
    """Generate assignments with 7 < days_remaining <= 14."""
    title = draw(st.text(min_size=1, max_size=50))
    weight = draw(st.integers(min_value=0, max_value=100))
    days_offset = draw(st.integers(min_value=8, max_value=14))  # Moderately urgent
    due_date = date.today() + timedelta(days=days_offset)
    
    assignment = Assignment(title, weight, due_date)
    tasks = draw(st.lists(tasks_strategy(), min_size=1, max_size=10))
    for task in tasks:
        assignment.add_task_object(task)
    
    return assignment

@st.composite
def low_weight_low_urgency_strategy(draw):
    """Generate assignments with weight < 20 and days_remaining > 14."""
    title = draw(st.text(min_size=1, max_size=50))
    weight = draw(st.integers(min_value=0, max_value=19))  # Low weight
    days_offset = draw(st.integers(min_value=15, max_value=365))  # Not urgent
    due_date = date.today() + timedelta(days=days_offset)
    
    assignment = Assignment(title, weight, due_date)
    tasks = draw(st.lists(tasks_strategy(), max_size=10))
    for task in tasks:
        assignment.add_task_object(task)
    
    return assignment

class TestLogicInvariants(unittest.TestCase):
    """
    This test class validates high-level properties and invariants of the business logic.
    Instead of checking specific inputs, we assert general truths that must hold for
    any valid, randomly generated data.
    """

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(assignment=assignments_strategy())
    def test_property_completed_assignment_is_always_low_criticality(self, assignment):
        """
        Property: If an assignment has all its tasks marked as complete, its
        criticality must ALWAYS be 'LOW', regardless of its weight or due date.
        """
        # Pre-condition: Ensure the assignment is 100% complete
        if not assignment.tasks:
            # If there are no tasks, progress is 0, so this property doesn't apply.
            # We can skip this case or handle it, but for clarity, we focus on assignments with tasks.
            pass
        else:
            for task in assignment.tasks:
                if not task.completed:
                    task.toggle_status()
            
            # Assertion: The core property we are testing
            self.assertEqual(assignment.get_progress(), 100)
            criticality = calculate_criticality(assignment)
            self.assertEqual(criticality, 'LOW')

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(assignment=assignments_strategy())
    def test_property_overdue_and_incomplete_is_always_danger(self, assignment):
        """
        Property: If an assignment is overdue (due date in the past) and not yet
        100% complete, its criticality must ALWAYS be 'DANGER'.
        This validates the highest-urgency rule in our system.
        """
        # We can't directly modify the assignment's due date after creation
        # in this setup, but Hypothesis will generate overdue assignments for us
        # based on the `days_offset` strategy.

        is_overdue = assignment.days_remaining < 0
        is_incomplete = assignment.get_progress() < 100

        if is_overdue and is_incomplete:
            criticality = calculate_criticality(assignment)
            self.assertEqual(criticality, 'DANGER')

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(assignment=urgent_assignment_strategy())
    def test_property_urgent_and_low_progress_is_danger(self, assignment):
        """
        Rule 2: If days_left <= 7 and progress < 50%, must be DANGER.
        """
        # Force low progress by completing less than half the tasks
        if len(assignment.tasks) > 0:
            num_to_complete = len(assignment.tasks) // 3  # Complete ~33%
            for i, task in enumerate(assignment.tasks):
                if i < num_to_complete:
                    if not task.completed:
                        task.toggle_status()
                else:
                    if task.completed:
                        task.toggle_status()
            
            progress = assignment.get_progress()
            if progress < 50:  # Only assert if we achieved low progress
                criticality = calculate_criticality(assignment)
                self.assertEqual(criticality, 'DANGER')
    
    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(assignment=urgent_assignment_strategy())
    def test_property_urgent_and_heavy_is_danger(self, assignment):
        """
        Rule 3: If days_left <= 7 and weight >= 40, must be DANGER.
        """
        assume(assignment._weight >= 40)
        assume(assignment.get_progress() < 100)  # Not completed
        
        criticality = calculate_criticality(assignment)
        self.assertEqual(criticality, 'DANGER')
    
    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(assignment=moderately_urgent_assignment_strategy())
    def test_property_moderately_urgent_low_progress_is_high(self, assignment):
        """
        Rule 4: If 7 < days_left <= 14 and progress < 50%, must be HIGH.
        """
        if len(assignment.tasks) > 0:
            # Complete about 1/3 of tasks to ensure low progress
            num_to_complete = len(assignment.tasks) // 3
            for i, task in enumerate(assignment.tasks):
                if i < num_to_complete:
                    if not task.completed:
                        task.toggle_status()
                else:
                    if task.completed:
                        task.toggle_status()
            
            progress = assignment.get_progress()
            if progress < 50:
                criticality = calculate_criticality(assignment)
                self.assertEqual(criticality, 'HIGH')
    
    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(assignment=moderately_urgent_assignment_strategy())
    def test_property_moderately_urgent_heavy_is_high(self, assignment):
        """
        Rule 5: If 7 < days_left <= 14 and weight >= 40, must be HIGH.
        """
        assume(assignment._weight >= 40)
        assume(assignment.get_progress() < 100)
        
        criticality = calculate_criticality(assignment)
        self.assertEqual(criticality, 'HIGH')

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(assignment=low_weight_low_urgency_strategy())
    def test_property_low_weight_low_urgency_never_danger(self, assignment):
        """
        If weight < 20 and days_left > 14, criticality should never be DANGER.
        """
        criticality = calculate_criticality(assignment)
        self.assertNotEqual(criticality, 'DANGER')
        
    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(assignment=assignments_strategy())
    def test_property_criticality_is_always_valid(self, assignment):
        """Meta-property: Criticality must always be one of the valid values."""
        criticality = calculate_criticality(assignment)
        self.assertIn(criticality, ['LOW', 'MEDIUM', 'HIGH', 'DANGER'])
    
