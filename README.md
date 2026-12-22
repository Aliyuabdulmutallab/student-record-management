# student-record-management
A beginner-friendly student record management project built with Python.
# student-record-management

A beginner-friendly student record management project built with Python.

## Features

- Add, view, search (by ID or name), and delete student records
- Track class levels and tracks (e.g., `SS2` with `Science` or `Art A`)
- Record or update subject scores (0–100) with automatic totals, averages, and letter grades
- Persistent JSON storage (`data/students.json`) using only the Python standard library
- One-click CSV summary export (`data/report.csv`)

## Project Structure

```text
student-record-management/
├── main.py
├── README.md
└── data/
    ├── students.json   # Created automatically on first save
    └── report.csv      # Created on CSV export
