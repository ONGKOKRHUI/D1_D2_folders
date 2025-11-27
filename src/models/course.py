"""
Author: Ong Kok Rhui
Description: Defines the Course data model.
"""

class Course:
    """Represents a university course."""
    def __init__(self, code, name):
        self._code = code
        self._name = name
        self._assignments = []

    @property
    def code(self):
        return self._code

    @property
    def name(self):
        return self._name
        
    @property
    def assignments(self):
        return self._assignments

    def add_assignment(self, assignment):
        self._assignments.append(assignment)
    
    def __str__(self):
        header = f"\n--- {self.code}: {self.name} ---"
        sorted_assignments = sorted(self.assignments, key=lambda a: a.due_date)
        assignment_strs = [str(asm) for asm in sorted_assignments]
        return "\n".join([header] + assignment_strs)