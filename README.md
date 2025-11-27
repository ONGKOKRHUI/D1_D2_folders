# UniTask Manager

UniTask Manager is a robust, console-based application designed to help university students manage their academic workload effectively. Unlike simple to-do lists, UniTask Manager implements an intelligent **Criticality Analysis** engine that prioritizes assignments based on a combination of their due dates, weightage, and current progress.

This project demonstrates high-reliability software engineering practices, incorporating **Property-Based Testing (PBT)** using the Hypothesis library to ensure the application handles complex edge cases and state transitions without failure.

## Key Features

*   **Course & Assignment Management**: Organize your academic life by creating courses and adding assignments to them.
*   **Task Breakdown**: Decompose large assignments into smaller, trackable sub-tasks.
*   **Status Tracking**: Mark tasks as complete and see your progress update in real-time.
*   **Deadline Filtering**: Quickly filter assignments to see what is due within the next 3, 7, or 30 days.
*   **Criticality Analysis System**: The core of the application. It automatically categorizes assignments into four priority levels:
    *   **DANGER**: Immediate action required (e.g., Overdue, or High Weight & Due Soon).
    *   **HIGH**: Urgent attention needed.
    *   **MEDIUM**: Steady progress required.
    *   **LOW**: Well under control or completed.

    *Note: The system intelligently balances factors. For example, an assignment due tomorrow might still be "LOW" criticality if it is already 100% complete.*

## Technologies Used

*   **Language**: Python 3
*   **Data Persistence**: JSON (Custom `DataHandler` implementation)
*   **Testing Frameworks**:
    *   `unittest` (Standard Library)
    *   `Hypothesis` (Property-Based Testing)
*   **Test Case Generation**: PICT (Pairwise Independent Combinatorial Testing) - *used for generating test vectors found in artifacts.*

## Getting Started

### Prerequisites

*   Python 3.8 or higher

### Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-username/unitask-manager.git
    cd unitask-manager
    ```

2.  **Create and activate a virtual environment (Recommended):**
    ```bash
    python3 -m venv venv

    # On macOS/Linux:
    source venv/bin/activate

    # On Windows:
    venv\Scripts\activate
    ```

3.  **Install dependencies:**
    The project relies on `hypothesis` for its advanced testing suite.
    ```bash
    pip install hypothesis
    ```

### Usage

To start the application, run the `run.py` script from the root directory:

```bash
python run.py
```

Follow the on-screen prompts to navigate the menu. Data is automatically saved to `data/course_data.json` upon quitting the application.

## Testing Strategy

This project employs a comprehensive testing strategy to ensure reliability.

### 1. Unit Testing
Standard unit tests cover individual components like the `AcademicManager`, `Course`, and `Assignment` models.

### 2. Property-Based Testing (Hypothesis)
We use the **Hypothesis** library to perform Property-Based Testing (PBT). Instead of writing static test cases (e.g., "add 2+2 and check if 4"), we define **properties** that must always hold true (e.g., "adding a course should never result in duplicate course codes" or "filtering by deadline should never return assignments due after the deadline").

Hypothesis generates thousands of random inputs and state sequences to try and break these properties, ensuring the application is robust against edge cases.

### Running the Tests

To run the full test suite (both standard and PBT):

```bash
python -m unittest discover tests
```

## Project Artifacts

The repository includes several documentation files providing insight into the development and testing process:
*   **D1_project_demo.txt**: A transcript demonstrating a typical usage session.
*   **D2_criticality_cases.txt**: Test cases derived for the criticality logic.
*   **H3 - Hypothesis Testing - Study Notes.pdf**: Notes on the PBT approach used.
*   **Test Case Design PDFs**: Detailed breakdown of how test cases were designed for Status and Criticality analyzers.
