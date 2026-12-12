from task_manager import add_task, list_tasks, load_tasks, save_tasks


def test_add_task_normalizes_title_and_due_date():
    tasks = []
    task = add_task(tasks, "  Submit report  ", "2027-01-26")
    assert task["title"] == "Submit report"
    assert task["status"] == "open"
    assert task["due"] == "2027-01-26"


def test_list_tasks_filters_by_status_and_due_date():
    tasks = [
        {"id": "a1", "title": "Plan", "status": "open", "due": "2027-01-26"},
        {"id": "b2", "title": "Write", "status": "done", "due": "2027-01-26"},
        {"id": "c3", "title": "Call", "status": "open", "due": "2027-01-27"},
    ]
    assert [task["id"] for task in list_tasks(tasks, status="open", due="2027-01-26")] == ["a1"]


def test_tasks_persist_and_missing_file_starts_empty(tmp_path):
    path = tmp_path / "nested" / "tasks.json"
    assert load_tasks(path) == []
    tasks = [add_task([], "Persist me")]
    save_tasks(path, tasks)
    assert load_tasks(path) == tasks
