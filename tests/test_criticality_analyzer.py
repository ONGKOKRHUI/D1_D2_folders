import unittest
from unittest.mock import Mock
from src.logic.criticality_analyzer import *

class TestCritcalityAnalyzer(unittest.TestCase):
    """Decision Table Testing for calculate_criticality (28 partitions)."""

    def create_mock_assignment(self, days_remaining, progress, weight, has_tasks=True):
        """Helper to create mock assignments."""
        mock_assignment = Mock()
        mock_assignment.days_remaining = days_remaining
        mock_assignment.get_progress.return_value = progress
        mock_assignment._weight = weight
        mock_assignment._tasks = [1] if has_tasks else []
        return mock_assignment

    
    """test cases for calculate_criticality"""
    # --- COMPLETED case ---
    import unittest
from unittest.mock import Mock
from src.logic.criticality_analyzer import *

class TestCritcalityAnalyzer(unittest.TestCase):
    """Decision Table Testing for calculate_criticality (reduced with PICT)."""

    def create_mock_assignment(self, days_remaining, progress, weight, has_tasks=True):
        """Helper to create mock assignments."""
        mock_assignment = Mock()
        mock_assignment.days_remaining = days_remaining
        mock_assignment.get_progress.return_value = progress
        mock_assignment._weight = weight
        mock_assignment._tasks = [1] if has_tasks else []
        return mock_assignment
    
    """test cases for calculate_criticality"""
    # --- COMPLETED case ---
    def test_case_01_completed(self):
        asm = self.create_mock_assignment(5, 100, 90)
        self.assertEqual(calculate_criticality(asm), "LOW")

    # --- Pairwise coverage cases ---
    def test_case_02_lowprog_highdays_highweight(self):
        asm = self.create_mock_assignment(1, 20, 50)
        self.assertEqual(calculate_criticality(asm), "DANGER")

    def test_case_07_lowprog_meddays_lowweight(self):
        asm = self.create_mock_assignment(10, 20, 10)
        self.assertEqual(calculate_criticality(asm), "HIGH")

    def test_case_09_lowprog_lowdays_medweight(self):
        asm = self.create_mock_assignment(30, 20, 30)
        self.assertEqual(calculate_criticality(asm), "MEDIUM")

    def test_case_12_medprog_highdays_medweight(self):
        asm = self.create_mock_assignment(5, 60, 30)
        self.assertEqual(calculate_criticality(asm), "DANGER")

    def test_case_16_medprog_meddays_lowweight(self):
        asm = self.create_mock_assignment(12, 60, 10)
        self.assertEqual(calculate_criticality(asm), "MEDIUM")

    def test_case_17_medprog_lowdays_highweight(self):
        asm = self.create_mock_assignment(25, 60, 50)
        self.assertEqual(calculate_criticality(asm), "MEDIUM")

    def test_case_22_highprog_highdays_lowweight(self):
        asm = self.create_mock_assignment(3, 80, 10)
        self.assertEqual(calculate_criticality(asm), "MEDIUM")

    def test_case_23_highprog_meddays_highweight(self):
        asm = self.create_mock_assignment(10, 80, 50)
        self.assertEqual(calculate_criticality(asm), "HIGH")

    def test_case_24_highprog_meddays_medweight(self):
        asm = self.create_mock_assignment(10, 80, 30)
        self.assertEqual(calculate_criticality(asm), "MEDIUM")

    def test_case_28_highprog_lowdays_lowweight(self):
        asm = self.create_mock_assignment(25, 80, 10)
        self.assertEqual(calculate_criticality(asm), "LOW")
    
    # -- EXTRA test case to reach 100% coverage --
    def test_case_20_highprog_highdays_highweight(self):
        asm = self.create_mock_assignment(3, 80, 50)
        self.assertEqual(calculate_criticality(asm), "DANGER")


