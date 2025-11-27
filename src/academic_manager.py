"""
Author: Ong Kok Rhui
Description: The central service for managing academic data.
This service handles all business logic and data manipulation.
"""
from datetime import date, timedelta
from src.models.course import Course
from src.models.assignment import Assignment

class AcademicManager:
    """Manages all courses, assignments, and their interactions."""

    def __init__(self, persistence_service):
        self._courses = []
        self._persistence_service = persistence_service

    def get_all_courses_sorted(self):
        """Returns a list of all courses, sorted by course code."""
        return sorted(self._courses, key=lambda c: c.code)

    def find_course(self, course_code):
        """Finds a course by its code (case-insensitive)."""
        for course in self._courses:
            if course.code.lower() == course_code.lower():
                return course
        return None

    def add_course(self, code, name):
        """Adds a new course if the code doesn't already exist."""
        if self.find_course(code):
            return None  # Indicate failure (course exists)
        new_course = Course(code, name)
        self._courses.append(new_course)
        return new_course

    def add_assignment_to_course(self, course_code, title, weight, days_due):
        """Adds a new assignment to a specified course."""
        course = self.find_course(course_code)
        if not course:
            return None
        
        due_date = date.today() + timedelta(days=days_due)
        new_assignment = Assignment(title, weight, due_date)
        course.add_assignment(new_assignment)
        return new_assignment

    def get_assignments_due_within(self, days):
        """Finds all assignments due within a certain number of days."""
        due_soon = []
        for course in self._courses:
            for assignment in course.assignments:
                if 0 <= assignment.days_remaining <= days:
                    due_soon.append((course, assignment))
        return sorted(due_soon, key=lambda item: (item[0].code, item[1].due_date))

    def load_all_data(self):
        """Loads course data from the persistence service."""
        self._courses = self._persistence_service.load()

    def save_all_data(self):
        """Saves all course data via the persistence service."""
        self._persistence_service.save(self._courses)

