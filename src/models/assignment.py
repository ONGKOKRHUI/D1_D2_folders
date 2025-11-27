"""
Author: Ong Kok Rhui
Description: Defines the Assignment data model.
"""
from datetime import date
from src.models.task import Task

class Assignment:
    """Represents an assignment for a course."""
    def __init__(self, title, weight, due_date):
        self._title = title
        self._weight = weight
        self._due_date = due_date
        self._tasks = []

    @property
    def title(self):
        return self._title

    @property
    def weight(self):
        return self._weight

    @property
    def due_date(self):
        return self._due_date
        
    @property
    def tasks(self):
        return self._tasks

    def add_task(self, description):
        self._tasks.append(Task(description))

    def add_task_object(self, task):
        """Helper to add an already created task object during loading."""
        self._tasks.append(task)
    
    def get_progress(self):
        if not self.tasks:
            return 0
        completed_count = sum(1 for task in self.tasks if task.completed)
        return (completed_count / len(self.tasks)) * 100

    @property
    def days_remaining(self):
        return (self.due_date - date.today()).days

    def __str__(self):
        marker = 'x' if self.get_progress() == 100 else ' '
        due_str = self.due_date.strftime('%Y-%m-%d')
        main_str = f"[{marker}] {self.title} - Due: {due_str} [Weight: {self.weight}%]"
        task_strs = [f"    - {task}" for task in self.tasks]
        return "\n".join([main_str] + task_strs)