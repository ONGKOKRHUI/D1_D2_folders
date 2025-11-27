import unittest
from datetime import date, timedelta

from hypothesis import given, strategies as st, settings, HealthCheck, assume

# Import the models and strategies from your other test files
from src.models.assignment import Assignment
from tests.test_pbt_criticality_logic import assignments_strategy

# Import the functions under test
from src.logic.status_analyzer import (
    get_progress_status,
    get_weight_importance,
    get_days_left_status
)

class TestStatusAnalyzerInvariants(unittest.TestCase):
    """
    Validates the properties of the individual status analyzer functions.
    This ensures the inputs to the main criticality logic are correct.
    """

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(assignment=assignments_strategy())
    def test_property_get_progress_status(self, assignment):
        """
        Property: The progress status must correctly map to the 
        percentage boundaries.
        """
        progress = assignment.get_progress()
        status = get_progress_status(assignment)
        
        if not assignment.tasks:
            self.assertEqual(status, "LOW")
        elif progress == 100:
            self.assertEqual(status, "COMPLETED")
        elif progress >= 70:
            self.assertEqual(status, "HIGH")
        elif progress >= 50:
            self.assertEqual(status, "MEDIUM")
        else:
            self.assertEqual(status, "LOW")

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(assignment=assignments_strategy())
    def test_property_get_weight_importance(self, assignment):
        """
        Property: The weight importance must correctly map to the 
        weight boundaries.
        """
        weight = assignment.weight
        importance = get_weight_importance(assignment)
        
        if weight >= 40:
            self.assertEqual(importance, "HIGH")
        elif weight >= 20:
            self.assertEqual(importance, "MEDIUM")
        else:
            self.assertEqual(importance, "LOW")

    @settings(suppress_health_check=[HealthCheck.function_scoped_fixture])
    @given(assignment=assignments_strategy())
    def test_property_get_days_left_status(self, assignment):
        """
        Property: The days_left status must correctly map to the 
        time-based boundaries.
        """
        days_left = assignment.days_remaining
        status = get_days_left_status(assignment)
        
        if days_left <= 0:
            self.assertEqual(status, "DANGER")
        elif days_left <= 7:
            self.assertEqual(status, "HIGH")
        elif days_left <= 14:
            self.assertEqual(status, "MEDIUM")
        else:
            self.assertEqual(status, "LOW")