"""
Author: Ong Kok Rhui
Description: This module contains functions for analyzing the status of an assignment.
"""

def get_progress_status(assignment):
    """
    Returns the progress of an assignment as a percentage.
    """
    if assignment._tasks:
        progress = assignment.get_progress()
        if progress == 100:
            return "COMPLETED"
        elif progress >= 70:
            return "HIGH"
        elif progress >= 50:
            return "MEDIUM"
        else:
            return "LOW"
    else:
        return "LOW"

def get_weight_importance(assignment):
    """
    Returns the weight of an assignment as a percentage.
    """
    weight = assignment._weight
    if weight >= 40:
        return "HIGH"
    elif weight >= 20:
        return "MEDIUM"
    else:
        return "LOW"

def get_days_left_status(assignment):
    """
    Returns the number of days left for an assignment.
    """
    days_left = assignment.days_remaining
    if days_left <= 0:
        return "DANGER"
    elif days_left <= 7:
        return "HIGH"
    elif days_left <= 14:
        return "MEDIUM"
    else:
        return "LOW"