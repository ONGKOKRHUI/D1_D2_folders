import unittest
from unittest.mock import Mock
from src.logic.status_analyzer import *

class TestStatusAnalyzer(unittest.TestCase):
    """Decision Table Testing for calculate_criticality (28 partitions)."""

    def create_mock_assignment(self, days_remaining, progress, weight, has_tasks=True):
        """Helper to create mock assignments."""
        mock_assignment = Mock()
        mock_assignment.days_remaining = days_remaining
        mock_assignment.get_progress.return_value = progress
        mock_assignment._weight = weight
        mock_assignment._tasks = [1] if has_tasks else []
        return mock_assignment

    """tests for get_progress_status using BVA and EP"""

    def test_progress_no_tasks(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=0, weight=10, has_tasks=False)
        self.assertEqual(get_progress_status(asm), "LOW")

    # BVA for LOW/HIGH/MEDIUM/COMPLETED thresholds
    def test_progress_low_boundary_0(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=0, weight=10)
        self.assertEqual(get_progress_status(asm), "LOW")

    def test_progress_low_boundary_49(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=49, weight=10)
        self.assertEqual(get_progress_status(asm), "LOW")

    def test_progress_medium_boundary_50(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=50, weight=10)
        self.assertEqual(get_progress_status(asm), "MEDIUM")
    
    def test_progress_medium_boundary_51(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=51, weight=10)
        self.assertEqual(get_progress_status(asm), "MEDIUM")

    def test_progress_medium_boundary_69(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=69, weight=10)
        self.assertEqual(get_progress_status(asm), "MEDIUM")

    def test_progress_high_boundary_70(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=70, weight=10)
        self.assertEqual(get_progress_status(asm), "HIGH")
    
    def test_progress_high_boundary_71(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=71, weight=10)
        self.assertEqual(get_progress_status(asm), "HIGH")

    def test_progress_high_boundary_99(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=99, weight=10)
        self.assertEqual(get_progress_status(asm), "HIGH")

    def test_progress_completed_boundary_100(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=100, weight=10)
        self.assertEqual(get_progress_status(asm), "COMPLETED")

    # EP representatives
    def test_progress_low_equivalence(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=25, weight=10)
        self.assertEqual(get_progress_status(asm), "LOW")

    def test_progress_medium_equivalence(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=60, weight=10)
        self.assertEqual(get_progress_status(asm), "MEDIUM")

    def test_progress_high_equivalence(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=85, weight=10)
        self.assertEqual(get_progress_status(asm), "HIGH")
    
    """tests for get_weight_importance using BVA and EP"""

    def test_weight_low_boundary_0(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=50, weight=0)
        self.assertEqual(get_weight_importance(asm), "LOW")

    def test_weight_low_boundary_19(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=50, weight=19)
        self.assertEqual(get_weight_importance(asm), "LOW")

    def test_weight_medium_boundary_20(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=50, weight=20)
        self.assertEqual(get_weight_importance(asm), "MEDIUM")
    
    def test_weight_medium_boundary_21(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=50, weight=21)
        self.assertEqual(get_weight_importance(asm), "MEDIUM")

    def test_weight_medium_boundary_39(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=50, weight=39)
        self.assertEqual(get_weight_importance(asm), "MEDIUM")

    def test_weight_high_boundary_40(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=50, weight=40)
        self.assertEqual(get_weight_importance(asm), "HIGH")
    
    def test_weight_high_boundary_41(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=50, weight=41)
        self.assertEqual(get_weight_importance(asm), "HIGH")

    # EP representatives
    def test_weight_low_equivalence(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=50, weight=10)
        self.assertEqual(get_weight_importance(asm), "LOW")

    def test_weight_medium_equivalence(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=50, weight=30)
        self.assertEqual(get_weight_importance(asm), "MEDIUM")

    def test_weight_high_equivalence(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=50, weight=80)
        self.assertEqual(get_weight_importance(asm), "HIGH")

    """tests for get_days_left_status using BVA and EP"""
    
    # ---------- BVA ----------
    def test_days_left_boundary_high_6(self):
        asm = self.create_mock_assignment(days_remaining=6, progress=50, weight=20)
        self.assertEqual(get_days_left_status(asm), "HIGH")

    def test_days_left_boundary_high_7(self):
        asm = self.create_mock_assignment(days_remaining=7, progress=50, weight=20)
        self.assertEqual(get_days_left_status(asm), "HIGH")

    def test_days_left_boundary_medium_8(self):
        asm = self.create_mock_assignment(days_remaining=8, progress=50, weight=20)
        self.assertEqual(get_days_left_status(asm), "MEDIUM")

    def test_days_left_boundary_medium_13(self):
        asm = self.create_mock_assignment(days_remaining=13, progress=50, weight=20)
        self.assertEqual(get_days_left_status(asm), "MEDIUM")

    def test_days_left_boundary_medium_14(self):
        asm = self.create_mock_assignment(days_remaining=14, progress=50, weight=20)
        self.assertEqual(get_days_left_status(asm), "MEDIUM")

    def test_days_left_boundary_low_15(self):
        asm = self.create_mock_assignment(days_remaining=15, progress=50, weight=20)
        self.assertEqual(get_days_left_status(asm), "LOW")

    # ---------- EP ----------
    def test_days_left_high_equivalence(self):
        asm = self.create_mock_assignment(days_remaining=3, progress=50, weight=20)
        self.assertEqual(get_days_left_status(asm), "HIGH")

    def test_days_left_medium_equivalence(self):
        asm = self.create_mock_assignment(days_remaining=10, progress=50, weight=20)
        self.assertEqual(get_days_left_status(asm), "MEDIUM")

    def test_days_left_low_equivalence(self):
        asm = self.create_mock_assignment(days_remaining=20, progress=50, weight=20)
        self.assertEqual(get_days_left_status(asm), "LOW")