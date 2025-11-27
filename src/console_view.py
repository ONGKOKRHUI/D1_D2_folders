"""
Author: Ong Kok Rhui
Description: Manages all console input and output for the application.
"""
from src import input_val
from src.logic import criticality_analyzer

class ConsoleUI:
    """Handles the command-line interface and user interaction."""

    def __init__(self, academic_manager):
        """Initialize a new ConsoleUI instance with the given academic manager."""
        self._manager = academic_manager
        self._is_running = True
        self._current_screen = self._display_main_menu

    def get_current_screen(self):
        """Returns a string representation of the current screen."""
        screen_map = {
            self._display_main_menu: "MAIN MENU",
            self._view_all: "VIEW ALL",
            self._add_course: "ADD COURSE",
            self._add_assignment: "ADD ASSIGNMENT",
            self._update_status: "UPDATE STATUS",
            self._filter_by_deadline: "FILTER BY DEADLINE",
            self._display_by_criticality: "DISPLAY BY CRITICALITY",
            self._quit: "QUIT"
        }
        return screen_map.get(self._current_screen, "UNKNOWN")

    def run(self):
        """Starts the main event loop for the UI."""
        while self._is_running:
            self._current_screen = self._display_main_menu
            self._display_main_menu()
            choice = input_val.read_integer_range("Enter your choice: ", 1, 7)
            self._process_main_menu_choice(choice)

    def _display_main_menu(self):
        """Displays the main menu of the application."""
        print("""
==================================
|        UniTask Manager         |
==================================
1. View Courses & Assignments
2. Add New Course
3. Add New Assignment
4. Update Assignment Status
5. Filter Assignments by Deadlines
6. Display Assignments by Criticality
7. Quit
        """)

    def _process_main_menu_choice(self, choice):
        """Routes user choice to the appropriate handler method."""
        menu_actions = {
            1: self._view_all,
            2: self._add_course,
            3: self._add_assignment,
            4: self._update_status,
            5: self._filter_by_deadline,
            6: self._display_by_criticality,
            7: self._quit
        }
        action = menu_actions.get(choice)
        if action:
            self._current_screen = action
            action()
        else:
            print("Invalid choice, please try again.")

    def _view_all(self):
        """Displays all courses and assignments in the database."""
        courses = self._manager.get_all_courses_sorted()
        print("\n--- All Courses and Assignments ---")
        if not courses:
            print("No courses found. Please add a course first.")
        else:
            for course in courses:
                print(course)

    def _add_course(self):
        """Adds a new course. If the course already exists, it does not add it again."""
        print("\n--- Creating New Course ---")
        code = input_val.read_string("Enter new course code: ").upper()
        name = input_val.read_string("Enter course name: ")
        
        if self._manager.add_course(code, name):
            print(f"\nCourse '{code} - {name}' created successfully!")
        else:
            print(f"\nError: Course with code {code} already exists.")


    def _add_assignment(self):
        """Adds a new assignment to a specified course."""
        print("\n--- Adding New Assignment ---")
        course_code = input_val.read_string("Enter course code: ").upper()
        course = self._manager.find_course(course_code)

        if not course:
            print(f"\nError: Course with code {course_code} not found.")
            return

        title = input_val.read_string("Assignment Title: ")
        weight = input_val.read_integer_range("Assignment Weight (%): ", 0, 100)
        days_due = input_val.read_integer_range("Due in how many days?: ", 0, 365)
        
        assignment = self._manager.add_assignment_to_course(course_code, title, weight, days_due)
        
        print("Enter tasks (type 'done' on a new line to finish):")
        while True:
            task_desc = input_val.read_string(f"  - Task: ")
            if task_desc.lower() == 'done':
                break
            assignment.add_task(task_desc)
        
        print(f"\nAssignment '{title}' added to course {course_code}.")


    def _update_status(self):
        """Updates the status of an assignment task."""
        print("\n--- Update Assignment Status ---")
        course_code = input_val.read_string("Enter course code: ").upper()
        course = self._manager.find_course(course_code)

        if not course or not course.assignments:
            print("\nCourse not found or has no assignments.")
            return

        for i, assignment in enumerate(course.assignments, 1):
            print(f"{i}: {assignment.title}")
        
        assign_choice = input_val.read_integer_range("Select assignment: ", 1, len(course.assignments))
        assignment = course.assignments[assign_choice - 1]

        if not assignment.tasks:
            print("\nThis assignment has no tasks to update.")
            return

        for i, task in enumerate(assignment.tasks, 1):
            print(f"{i}: {task}")
        
        task_choice = input_val.read_integer_range("Select task to toggle: ", 1, len(assignment.tasks))
        task = assignment.tasks[task_choice - 1]
        task.toggle_status()
        print(f"\nTask '{task.description}' is now marked as {'complete' if task.completed else 'incomplete'}.")


    def _filter_by_deadline(self):
        """Displays all assignments due within a certain number of days."""
        print("\n--- Filter Assignments by Deadline ---")
        days = input_val.read_integer_range("Show assignments due within how many days?: ", 0, 365)
        assignments = self._manager.get_assignments_due_within(days)
        
        if not assignments:
            print(f"\nNo assignments due within the next {days} days.")
            return

        current_code = ""
        for course, assignment in assignments:
            if course.code != current_code:
                print(f"\n--- {course.code}: {course.name} ---")
                current_code = course.code
            print(assignment)

    def _display_by_criticality(self):
        """Displays all assignments sorted by criticality (DANGER, HIGH, MEDIUM, LOW)"""
        print("\n--- Assignments by Criticality ---")
        all_assignments = []
        for course in self._manager.get_all_courses_sorted():
            for assignment in course.assignments:
                criticality = criticality_analyzer.calculate_criticality(assignment)
                all_assignments.append((criticality, course, assignment))

        if not all_assignments:
            print("\nNo assignments to display.")
            return
            
        crit_order = {"DANGER": 0, "HIGH": 1, "MEDIUM": 2, "LOW": 3}
        all_assignments.sort(key=lambda item: (crit_order[item[0]], item[1].code, item[2].due_date))
        
        for criticality, course, assignment in all_assignments:
            print(f"\n--- {course.code}: {course.name} ---")
            print(f"CRITICALITY: {criticality}")
            print(assignment)

    def _quit(self):
        """Saves data and stops the application loop."""
        print("\nSaving data...")
        self._manager.save_all_data()
        self._is_running = False
        print("Goodbye!")