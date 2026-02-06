#!/usr/bin/env python3
"""
Todo Tracker - Simple command-line task management
"""

import json
import os
from datetime import datetime, date
from typing import List, Dict, Optional

DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
TASKS_FILE = os.path.join(DATA_DIR, 'tasks.json')

class Task:
    def __init__(self, id: int, title: str, description: str = "", priority: str = "medium",
                 due_date: Optional[str] = None, completed: bool = False, progress: int = 0):
        self.id = id
        self.title = title
        self.description = description
        self.priority = priority  # low, medium, high
        self.due_date = due_date  # YYYY-MM-DD
        self.completed = completed
        self.progress = progress  # 0-100
        self.created_at = datetime.now().isoformat()
        self.updated_at = self.created_at

    def to_dict(self) -> Dict:
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'priority': self.priority,
            'due_date': self.due_date,
            'completed': self.completed,
            'progress': self.progress,
            'created_at': self.created_at,
            'updated_at': self.updated_at
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Task':
        task = cls(
            id=data['id'],
            title=data['title'],
            description=data.get('description', ''),
            priority=data.get('priority', 'medium'),
            due_date=data.get('due_date'),
            completed=data.get('completed', False),
            progress=data.get('progress', 0)
        )
        task.created_at = data.get('created_at', task.created_at)
        task.updated_at = data.get('updated_at', task.updated_at)
        return task

class TodoTracker:
    def __init__(self):
        self.tasks: List[Task] = []
        self.next_id = 1
        self.load_tasks()

    def load_tasks(self):
        if os.path.exists(TASKS_FILE):
            try:
                with open(TASKS_FILE, 'r') as f:
                    data = json.load(f)
                    self.tasks = [Task.from_dict(task_data) for task_data in data.get('tasks', [])]
                    self.next_id = data.get('next_id', 1)
            except (json.JSONDecodeError, KeyError):
                print("Warning: Could not load tasks file. Starting fresh.")
                self.tasks = []
                self.next_id = 1

    def save_tasks(self):
        os.makedirs(DATA_DIR, exist_ok=True)
        data = {
            'tasks': [task.to_dict() for task in self.tasks],
            'next_id': self.next_id
        }
        with open(TASKS_FILE, 'w') as f:
            json.dump(data, f, indent=2)

    def add_task(self, title: str, description: str = "", priority: str = "medium", due_date: Optional[str] = None) -> Task:
        task = Task(self.next_id, title, description, priority, due_date)
        self.tasks.append(task)
        self.next_id += 1
        self.save_tasks()
        return task

    def list_tasks(self, show_completed: bool = False) -> List[Task]:
        if show_completed:
            return self.tasks
        return [task for task in self.tasks if not task.completed]

    def get_task(self, task_id: int) -> Optional[Task]:
        for task in self.tasks:
            if task.id == task_id:
                return task
        return None

    def complete_task(self, task_id: int) -> bool:
        task = self.get_task(task_id)
        if task:
            task.completed = True
            task.progress = 100
            task.updated_at = datetime.now().isoformat()
            self.save_tasks()
            return True
        return False

    def update_progress(self, task_id: int, progress: int) -> bool:
        task = self.get_task(task_id)
        if task and 0 <= progress <= 100:
            task.progress = progress
            if progress == 100:
                task.completed = True
            task.updated_at = datetime.now().isoformat()
            self.save_tasks()
            return True
        return False

    def delete_task(self, task_id: int) -> bool:
        task = self.get_task(task_id)
        if task:
            self.tasks.remove(task)
            self.save_tasks()
            return True
        return False

def print_task(task: Task, index: int = None):
    status = "✓" if task.completed else "○"
    priority_icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(task.priority, "🟡")
    due_info = f" (Due: {task.due_date})" if task.due_date else ""
    progress_info = f" [{task.progress}%]" if task.progress > 0 else ""
    desc = f" - {task.description}" if task.description else ""
    id_prefix = f"{task.id}. " if index is None else f"{index}. "
    print(f"{id_prefix}{status} {priority_icon} {task.title}{desc}{progress_info}{due_info}")

def main():
    tracker = TodoTracker()

    print("Todo Tracker")
    print("Commands: add, list, complete <id>, progress <id> <0-100>, delete <id>, quit")

    while True:
        try:
            cmd = input("\n> ").strip().lower()
            if not cmd:
                continue

            parts = cmd.split()
            command = parts[0]

            if command == "quit" or command == "q":
                break
            elif command == "add" or command == "a":
                title = input("Title: ").strip()
                if not title:
                    print("Title required")
                    continue
                description = input("Description (optional): ").strip()
                priority = input("Priority (low/medium/high) [medium]: ").strip().lower() or "medium"
                if priority not in ["low", "medium", "high"]:
                    priority = "medium"
                due_date = input("Due date (YYYY-MM-DD, optional): ").strip()
                if due_date and not validate_date(due_date):
                    print("Invalid date format")
                    continue
                task = tracker.add_task(title, description, priority, due_date or None)
                print(f"Added task {task.id}")
            elif command == "list" or command == "l":
                show_all = len(parts) > 1 and parts[1] == "all"
                tasks = tracker.list_tasks(show_completed=show_all)
                if not tasks:
                    print("No tasks")
                else:
                    for i, task in enumerate(tasks, 1):
                        print_task(task, i)
            elif command == "complete" or command == "c":
                if len(parts) < 2:
                    print("Usage: complete <id>")
                    continue
                try:
                    task_id = int(parts[1])
                    if tracker.complete_task(task_id):
                        print(f"Completed task {task_id}")
                    else:
                        print("Task not found")
                except ValueError:
                    print("Invalid task ID")
            elif command == "progress" or command == "p":
                if len(parts) < 3:
                    print("Usage: progress <id> <0-100>")
                    continue
                try:
                    task_id = int(parts[1])
                    progress = int(parts[2])
                    if tracker.update_progress(task_id, progress):
                        print(f"Updated progress for task {task_id} to {progress}%")
                    else:
                        print("Task not found or invalid progress")
                except ValueError:
                    print("Invalid task ID or progress")
            elif command == "delete" or command == "d":
                if len(parts) < 2:
                    print("Usage: delete <id>")
                    continue
                try:
                    task_id = int(parts[1])
                    if tracker.delete_task(task_id):
                        print(f"Deleted task {task_id}")
                    else:
                        print("Task not found")
                except ValueError:
                    print("Invalid task ID")
            else:
                print("Unknown command")
        except KeyboardInterrupt:
            break
        except EOFError:
            break

    print("\nGoodbye!")

def validate_date(date_str: str) -> bool:
    try:
        date.fromisoformat(date_str)
        return True
    except ValueError:
        return False

if __name__ == "__main__":
    main()