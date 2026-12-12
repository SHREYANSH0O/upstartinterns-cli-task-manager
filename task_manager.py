"""Installable command-line task manager backed by a local JSON file."""

import argparse
import json
from datetime import date
from pathlib import Path
from uuid import uuid4


def load_tasks(path: Path) -> list[dict[str, str]]:
    try:
        value = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []
    return value if isinstance(value, list) else []


def save_tasks(path: Path, tasks: list[dict[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary_path = path.with_suffix(path.suffix + ".tmp")
    temporary_path.write_text(json.dumps(tasks, indent=2) + "\n", encoding="utf-8")
    temporary_path.replace(path)


def add_task(tasks: list[dict[str, str]], title: str, due: str | None = None) -> dict[str, str]:
    title = title.strip()
    if not title:
        raise ValueError("Task title cannot be empty.")
    if due:
        try:
            due = date.fromisoformat(due).isoformat()
        except ValueError as exc:
            raise ValueError("Due date must be a real date in YYYY-MM-DD format.") from exc
    task = {"id": uuid4().hex[:8], "title": title, "status": "open", "due": due or ""}
    tasks.append(task)
    return task


def list_tasks(tasks: list[dict[str, str]], status: str | None = None, due: str | None = None) -> list[dict[str, str]]:
    filtered = tasks
    if status:
        filtered = [task for task in filtered if task["status"] == status]
    if due:
        filtered = [task for task in filtered if task.get("due") == due]
    return filtered


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage tasks stored in a JSON file.")
    parser.add_argument("--file", type=Path, default=Path("tasks.json"), help="data file (default: tasks.json)")
    commands = parser.add_subparsers(dest="command", required=True)
    add = commands.add_parser("add", help="add a task")
    add.add_argument("title")
    add.add_argument("--due", help="due date in YYYY-MM-DD format")
    show = commands.add_parser("list", help="list tasks")
    show.add_argument("--status", choices=("open", "done"))
    show.add_argument("--due", help="show tasks due on YYYY-MM-DD")
    done = commands.add_parser("done", help="mark a task complete")
    done.add_argument("id")
    remove = commands.add_parser("delete", help="delete a task")
    remove.add_argument("id")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    tasks = load_tasks(args.file)
    if args.command == "add":
        try:
            task = add_task(tasks, args.title, args.due)
        except ValueError as error:
            print(error)
            return 2
        save_tasks(args.file, tasks)
        print(f"Added [{task['id']}] {task['title']}")
    elif args.command == "list":
        matches = list_tasks(tasks, args.status, args.due)
        if not matches:
            print("No matching tasks.")
        for task in matches:
            due_label = f" (due {task['due']})" if task.get("due") else ""
            print(f"[{task['id']}] {task['status']}: {task['title']}{due_label}")
    elif args.command == "done":
        task = next((item for item in tasks if item["id"] == args.id), None)
        if task is None:
            print(f"No task found with id {args.id}.")
            return 1
        task["status"] = "done"
        save_tasks(args.file, tasks)
        print(f"Completed [{task['id']}] {task['title']}")
    elif args.command == "delete":
        remaining = [task for task in tasks if task["id"] != args.id]
        if len(remaining) == len(tasks):
            print(f"No task found with id {args.id}.")
            return 1
        save_tasks(args.file, remaining)
        print(f"Deleted task {args.id}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
