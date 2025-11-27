import unittest
from unittest.mock import patch, mock_open
import json
from datetime import date

from src.data_handler import DataHandler
from src.models.course import Course
from src.models.assignment import Assignment
from src.models.task import Task

class TestDataHandler(unittest.TestCase):

    def setUp(self):
        self.filepath = 'data/test_courses.json'
        self.service = DataHandler(self.filepath)
        # Sample data representing the structure of objects
        self.sample_course = Course("CS101", "Intro to CS")
        assignment = Assignment("Homework 1", 20, date(2023, 10, 30))
        assignment.add_task_object(Task("Complete part 1", True))
        assignment.add_task_object(Task("Complete part 2", False))
        self.sample_course.add_assignment(assignment)
        self.courses_list = [self.sample_course]


    def test_load_success(self):
        """Test successful deserialization from a JSON file."""
        json_data = """
        [
            {
                "code": "PY201",
                "name": "Python Basics",
                "assignments": [
                    {
                        "title": "Lab 1",
                        "weight": 10,
                        "due_date": "2023-11-15",
                        "tasks": [
                            {"description": "Setup environment", "completed": true},
                            {"description": "Write script", "completed": false}
                        ]
                    }
                ]
            }
        ]
        """
        # Patch 'open' to return our JSON data
        with patch('builtins.open', mock_open(read_data=json_data)) as mocked_file:
            courses = self.service.load()
            
            self.assertEqual(len(courses), 1)
            course = courses[0]
            self.assertEqual(course.code, "PY201")
            self.assertEqual(len(course.assignments), 1)
            
            assignment = course.assignments[0]
            self.assertEqual(assignment.title, "Lab 1")
            self.assertEqual(assignment.due_date, date(2023, 11, 15))
            
            self.assertEqual(len(assignment.tasks), 2)
            self.assertTrue(assignment.tasks[0].completed)
            self.assertFalse(assignment.tasks[1].completed)


    def test_save_success(self):
        """Test successful serialization of course data to a JSON file."""
        # Use mock_open to capture what's being written
        m = mock_open()
        with patch('builtins.open', m):
            self.service.save(self.courses_list)

        # Verify open was called correctly for writing
        m.assert_called_once_with(self.filepath, 'w')
        
        # Get the handle to the file mock
        handle = m()
        
        # Get all write calls and join them
        written_data = "".join(c[0][0] for c in handle.write.call_args_list)

        # The output from json.dump should match our expected structure
        loaded_data = json.loads(written_data)
        
        self.assertEqual(len(loaded_data), 1)
        self.assertEqual(loaded_data[0]['code'], "CS101")
        self.assertEqual(loaded_data[0]['assignments'][0]['title'], "Homework 1")
        self.assertEqual(loaded_data[0]['assignments'][0]['tasks'][0]['description'], "Complete part 1")
        self.assertTrue(loaded_data[0]['assignments'][0]['tasks'][0]['completed'])

