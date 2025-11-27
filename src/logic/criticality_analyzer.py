"""
Author: Ong Kok Rhui
Description: Core business logic for the UniTask Manager.
"""
from src.logic.status_analyzer import *

def calculate_criticality(assignment): 
    """
    Determines the criticality of an assignment based on its
    due date, weight, and current progress.

    Returns:
        A string: "DANGER", "HIGH", "MEDIUM", or "LOW".
    """
    progress_status = get_progress_status(assignment)
    weight_importance = get_weight_importance(assignment)
    days_left_status = get_days_left_status(assignment)

    # Rule 1: Completed work is always LOW
    if progress_status == "COMPLETED":
        return "LOW"

    # New Rule: Overdue and incomplete is always DANGER
    if days_left_status == "DANGER" and progress_status in ("LOW", "MEDIUM", "HIGH"):
        return "DANGER"
    
    # Rule 2: Very urgent and not enough progress
    if days_left_status == "HIGH" and progress_status in ("LOW", "MEDIUM"):
        return "DANGER"

    # Rule 3: Urgent and heavy
    if days_left_status == "HIGH" and weight_importance == "HIGH":
        return "DANGER"

    # Rule 4: Moderately urgent with insufficient progress
    if days_left_status == "MEDIUM" and progress_status == "LOW":
        return "HIGH"

    # Rule 5: Moderately urgent and heavy
    if days_left_status == "MEDIUM" and weight_importance == "HIGH":
        return "HIGH"

    # Rule 6: Otherwise, weight or moderate urgency → MEDIUM
    if weight_importance in ("HIGH", "MEDIUM") or days_left_status in ("HIGH", "MEDIUM"):
        return "MEDIUM"

    # Other conditions
    return "LOW"