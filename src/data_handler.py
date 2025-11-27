"""
Author: Ong Kok Rhui
Description: Service responsible for loading from and saving to a JSON file.
"""
import json
import sys
from datetime import datetime, date
from src.models.course import Course
from src.models.assignment import Assignment
from src.models.task import Task

class DataHandler:
    """Handles the serialization and deserialization of data."""

    def __init__(self, filepath):
        self._filepath = filepath

    def load(self):
        """Loads and deserializes course data from the JSON file."""
        try:
            with open(self._filepath, 'r') as f:
                data = json.load(f)
            
            courses = []
            for course_dict in data:
                course = Course(course_dict['code'], course_dict['name'])
                for assign_dict in course_dict.get('assignments', []):
                    due_date = datetime.strptime(assign_dict['due_date'], '%Y-%m-%d').date()
                    assignment = Assignment(assign_dict['title'], assign_dict['weight'], due_date)
                    for task_dict in assign_dict.get('tasks', []):
                        task = Task(task_dict['description'], task_dict['completed'])
                        assignment.add_task_object(task)
                    course.add_assignment(assignment)
                courses.append(course)
            return courses
        except FileNotFoundError:
            return []  # Return empty list if no file exists
        except Exception as e:
            print(f"FATAL: Error loading data from {self._filepath}: {e}. Exiting.")
            sys.exit()

    def save(self, courses):
        """Serializes and saves course data to the JSON file."""
        try:
            with open(self._filepath, 'w') as f:
                json.dump(courses, f, cls=self._UniTaskEncoder, indent=4)
        except Exception as e:
            print(f"ERROR: Could not save data to {self._filepath}: {e}.")

    class _UniTaskEncoder(json.JSONEncoder):
        """Custom internal JSON encoder for data models."""
        def default(self, obj):
            if isinstance(obj, Course):
                return {'code': obj.code, 'name': obj.name, 'assignments': obj.assignments}
            if isinstance(obj, Assignment):
                return {'title': obj.title, 'weight': obj.weight, 'due_date': obj.due_date, 'tasks': obj.tasks}
            if isinstance(obj, Task):
                return {'description': obj.description, 'completed': obj.completed}
            if isinstance(obj, date):
                return obj.isoformat()
            return super().default(obj)
