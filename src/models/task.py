"""
Author: Ong Kok Rhui
Description: Defines the Task data model.
"""

class Task:
    """Represents a single task within an assignment."""
    def __init__(self, description, completed=False):
        self._description = description
        self._completed = completed

    @property
    def description(self):
        return self._description

    @property
    def completed(self):
        return self._completed

    def toggle_status(self):
        self._completed = not self._completed
    
    def __str__(self):
        marker = 'x' if self.completed else ' '
        return f"[{marker}] {self.description}"
