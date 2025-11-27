import unittest
import json
import os
from datetime import date, timedelta

from hypothesis import given, strategies as st, settings, HealthCheck

from src.models.course import Course
from src.models.assignment import Assignment
from src.models.task import Task
from src.data_handler import DataHandler

# --- Custom Hypothesis Strategies for the full data model ---
# Reuse the strategies from the logic tests and build on them.

# Import or redefine the task and assignment strategies
from tests.test_pbt_criticality_logic import tasks_strategy, assignments_strategy

# Strategy to generate a single Course object
@st.composite
def courses_strategy(draw):
    # Generate a plausible course code (e.g., FIT2107)
    code = draw(st.text(st.characters(min_codepoint=65, max_codepoint=90), min_size=3, max_size=3)) + \
           draw(st.text(st.characters(min_codepoint=48, max_codepoint=57), min_size=4, max_size=4))
    name = draw(st.text(min_size=5, max_size=50))
    
    course = Course(code, name)
    
    # A course can have between 0 and 5 assignments
    assignments = draw(st.lists(assignments_strategy(), max_size=5))
    for assignment in assignments:
        course.add_assignment(assignment)
        
    return course

# Strategy to generate the complete data structure: a list of courses
# .map() to ensure course codes are unique, as this is a system requirement.
lists_of_courses_strategy = st.lists(courses_strategy(), min_size=0, max_size=10).map(
    lambda courses: list({c.code: c for c in courses}.values())
)

# A temporary file path for our tests
TEST_FILE = "test_data.json"


class TestDataHandlerRoundTrip(unittest.TestCase):
    """
    This test class validates the integrity of the entire data persistence layer.
    It ensures that data can be saved to JSON and then loaded back into memory
    without any loss or corruption of information, regardless of the data's structure.
    """
    
    def setUp(self):
        self.data_handler = DataHandler(TEST_FILE)

    def tearDown(self):
        # Clean up the created test file after each test run
        if os.path.exists(TEST_FILE):
            os.remove(TEST_FILE)

    @settings(deadline=500, suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(courses_in=lists_of_courses_strategy)
    def test_property_save_load_round_trip_is_symmetrical(self, courses_in):
        """
        Property: For any valid list of courses, saving it to a file and
        immediately loading it back should result in an identical data structure.
        This is a powerful test of the serialization and deserialization logic.
        """
        # 1. Save the randomly generated data to the file
        self.data_handler.save(courses_in)
        
        # 2. Load the data back from the file
        courses_out = self.data_handler.load()
        
        # 3. Assert that the data is identical
        # We can't just do `assertEqual(courses_in, courses_out)` because the objects
        # will be different instances in memory. We need to compare their contents.
        self.assertEqual(len(courses_in), len(courses_out))
        
        # Sort both lists by course code to ensure a consistent comparison order
        courses_in.sort(key=lambda c: c.code)
        courses_out.sort(key=lambda c: c.code)
        
        for course_in, course_out in zip(courses_in, courses_out):
            self.assertEqual(course_in.code, course_out.code)
            self.assertEqual(course_in.name, course_out.name)
            self.assertEqual(len(course_in.assignments), len(course_out.assignments))
            
            # Sort assignments by title for consistent comparison
            course_in.assignments.sort(key=lambda a: a.title)
            course_out.assignments.sort(key=lambda a: a.title)

            for assign_in, assign_out in zip(course_in.assignments, course_out.assignments):
                self.assertEqual(assign_in.title, assign_out.title)
                self.assertEqual(assign_in.weight, assign_out.weight)
                self.assertEqual(assign_in.due_date, assign_out.due_date)
                self.assertEqual(len(assign_in.tasks), len(assign_out.tasks))