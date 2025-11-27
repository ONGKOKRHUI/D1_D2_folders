import unittest
from unittest.mock import Mock
from collections import namedtuple
from datetime import date, timedelta

from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, rule, precondition, invariant

from src.academic_manager import AcademicManager
from src.data_handler import DataHandler # Used for a mock persistence service

# A lightweight model to represent an assignment's state for our test
AssignmentModel = namedtuple("AssignmentModel", ["title", "due_date"])

class ComprehensiveAcademicManagerState(RuleBasedStateMachine):
    """
    A comprehensive state machine for the AcademicManager.
    
    This test models the manager's internal state (courses and assignments)
    and validates the correctness of ALL public methods (both "write" methods
    like add_course and "read" methods like get_assignments_due_within)
    by comparing their behavior against our internal model.
    """
    
    def __init__(self):
        super().__init__()
        
        # 1. Setup the real object under test
        # We use a Mock for the persistence layer, as we're not testing that here.
        self.mock_persistence = Mock(spec=DataHandler)
        self.mock_persistence.load.return_value = []
        self.manager = AcademicManager(self.mock_persistence)
        self.manager.load_all_data() # Load the empty list
        
        # 2. Setup our internal "shadow" model
        # This model will mirror the manager's state. It's more complex now.
        # Format: { course_code: {"name": str, "assignments": [AssignmentModel]} }
        self.model_state = {}

    # --- "WRITE" RULES (Mutate the state) ---

    @rule(
        code=st.text(st.characters(min_codepoint=65, max_codepoint=90), min_size=3, max_size=7),
        name=st.text(min_size=1, max_size=50)
    )
    def add_course(self, code, name):
        """Rule: Add a new course."""
        result = self.manager.add_course(code, name)
        
        if code not in self.model_state:
            # Course doesn't exist: It should be added successfully
            self.model_state[code] = {"name": name, "assignments": []}
            assert result is not None
            assert result.code == code
        else:
            # Course already exists: Add should fail and return None
            assert result is None

    @precondition(lambda self: len(self.model_state) > 0)
    @rule(data=st.data())
    def add_assignment(self, data):
        """Rule: Add an assignment to a randomly chosen, existing course."""
        # Draw strategies dynamically based on the current state
        target_code = data.draw(st.sampled_from(list(self.model_state.keys())))
        title = data.draw(st.text(min_size=1, max_size=50))
        weight = data.draw(st.integers(min_value=0, max_value=100))
        days_due_offset = data.draw(st.integers(min_value=-30, max_value=365))
        
        due_date = date.today() + timedelta(days=days_due_offset)
        
        # Perform the action on the real object
        assignment = self.manager.add_assignment_to_course(target_code, title, weight, days_due_offset)
        
        # Update our internal model
        new_asm_model = AssignmentModel(title=title, due_date=due_date)
        self.model_state[target_code]["assignments"].append(new_asm_model)
        
        # Assert correctness of the returned object
        assert assignment is not None
        assert assignment.title == title
        assert assignment.weight == weight
        assert assignment.due_date == due_date

    # --- "READ" RULES (Validate the state) ---

    @rule(data=st.data())
    def find_course(self, data):
        """Rule: Check if find_course works for both existing and non-existing courses."""
        # Strategy: 50% chance to search for a real code, 50% for a random one
        if self.model_state and data.draw(st.booleans()):
            # Search for a real course
            code_to_find = data.draw(st.sampled_from(list(self.model_state.keys())))
            expected_name = self.model_state[code_to_find]["name"]
            
            found_course = self.manager.find_course(code_to_find)
            assert found_course is not None
            assert found_course.code == code_to_find
            assert found_course.name == expected_name
        else:
            # Search for a fake course
            code_to_find = data.draw(st.text(min_size=1).filter(lambda x: x not in self.model_state))
            found_course = self.manager.find_course(code_to_find)
            assert found_course is None

    @rule()
    def get_all_courses_sorted(self):
        """Rule: Check if the manager returns all courses in the correct sorted order."""
        sorted_courses = self.manager.get_all_courses_sorted()
        manager_codes = [c.code for c in sorted_courses]
        
        model_sorted_codes = sorted(list(self.model_state.keys()))
        
        assert manager_codes == model_sorted_codes

    @rule(days=st.integers(min_value=0, max_value=365))
    def get_assignments_due_within(self, days):
        """
        Rule: Check if the manager correctly finds assignments due within 'days'.
        This is a powerful test that compares the manager's result against
        a result calculated from our own internal model.
        """
        # 1. Get the actual result from the object under test
        manager_result = self.manager.get_assignments_due_within(days)
        # Convert to a comparable format: (code, due_date)
        manager_tuples = [(c.code, a.due_date) for c, a in manager_result]
        
        # 2. Calculate the expected result from our model
        expected_tuples = []
        today = date.today()
        for code, data in self.model_state.items():
            for asm in data["assignments"]:
                days_remaining = (asm.due_date - today).days
                if 0 <= days_remaining <= days:
                    expected_tuples.append((code, asm.due_date))
                    
        # 3. Sort our expected list just like the manager does
        expected_sorted_tuples = sorted(expected_tuples, key=lambda item: (item[0], item[1]))
        
        # 4. Assert they are identical
        assert manager_tuples == expected_sorted_tuples

    # --- "ACTION" RULE (Trigger side-effects) ---
    
    @rule()
    def save_all_data(self):
        """Rule: Verify the save operation is called correctly."""
        self.manager.save_all_data()
        # Assert the mock was called with the manager's current internal course list
        self.mock_persistence.save.assert_called_with(self.manager._courses)

    # --- INVARIANTS (Must be true after EVERY rule) ---

    @invariant()
    def course_uniqueness(self):
        """
        Invariant: The manager must never contain duplicate course codes.
        (This is the one that failed)
        """
        codes = [c.code for c in self.manager._courses]
        assert len(codes) == len(set(codes))

    @invariant()
    def model_and_manager_are_in_sync(self):
        """
        Invariant: Our model and the manager must be perfectly in sync.
        This is a powerful check on the overall state integrity.
        """
        # Check course count
        assert len(self.model_state) == len(self.manager._courses)
        
        # Check assignment counts for each course
        for course in self.manager._courses:
            # Course code from manager must be in our model
            assert course.code in self.model_state
            
            # Number of assignments must match
            model_assignments = self.model_state[course.code]["assignments"]
            assert len(course.assignments) == len(model_assignments)

# Expose the state machine to the unittest framework
TestAcademicManagerPBT = ComprehensiveAcademicManagerState.TestCase