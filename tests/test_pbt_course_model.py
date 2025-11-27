import unittest
from datetime import date

from hypothesis import given, strategies as st, settings, HealthCheck
from src.models.course import Course
from src.models.assignment import Assignment

# --- Custom Hypothesis Strategies ---

assignment_strategy = st.builds(
    Assignment,
    title=st.text(
        alphabet=st.characters(blacklist_categories=('Cc', 'Cs')), 
        min_size=1, 
        max_size=50
    ),
    weight=st.integers(0, 100),
    due_date=st.dates(min_value=date(2020, 1, 1), max_value=date(2030, 1, 1))
)

# Strategy to generate a base Course
course_base_strategy = st.builds(
    Course,
    code=st.text(
        alphabet=st.characters(blacklist_categories=('Cc', 'Cs')), 
        min_size=3, 
        max_size=7
    ),
    name=st.text(
        alphabet=st.characters(blacklist_categories=('Cc', 'Cs')), 
        min_size=1
    ),
)

class TestCourseModelInvariants(unittest.TestCase):
    """Validates the properties of the Course model."""

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(course=course_base_strategy)
    def test_property_initialization(self, course):
        """Property: A new course is initialized with no assignments."""
        self.assertEqual(len(course.assignments), 0)
        self.assertIn(course.code, str(course))
        self.assertIn(course.name, str(course))

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(course=course_base_strategy,
           assignments=st.lists(assignment_strategy, max_size=10, unique_by=lambda a: a.due_date))
    def test_property_str_lists_assignments_by_due_date(self, course, assignments):
        """
        Property: The __str__ method must always list assignments
        sorted by their due_date, regardless of the order they were added.
        (We use unique_by=due_date to make this test simpler to write)
        """
        if not assignments:
            # Nothing to test if no assignments are added
            return

        # Add assignments to the course
        for assign in assignments:
            course.add_assignment(assign)
        
        # Get the list of assignments sorted by due date, as expected
        sorted_assignments = sorted(assignments, key=lambda a: a.due_date)
        
        # Get the string output from the course
        output_lines = str(course).splitlines()
        
        # Extract just the assignment lines (they start with '[ ]' or '[x]')
        assignment_lines = [line for line in output_lines if line.strip().startswith('[')]
        
        self.assertEqual(len(assignment_lines), len(sorted_assignments))
        
        # Check that the assignments appear in the correct, sorted order
        for i, line in enumerate(assignment_lines):
            expected_title = sorted_assignments[i].title
            expected_date_str = sorted_assignments[i].due_date.strftime('%Y-%m-%d')
            
            self.assertIn(expected_title, line)
            self.assertIn(expected_date_str, line)