# CLI Task Manager

Task 04 internship capstone: an installable command-line task manager with `argparse` subcommands, status and due-date filters, and pytest coverage.

## Install

Requires Python 3.10 or newer:

```console
python -m pip install -e ".[test]"
```

## Examples

```console
task-manager --help
task-manager add "Finish project" --due 2027-01-26
task-manager list --status open
task-manager list --due 2027-01-26
task-manager done <id>
task-manager delete <id>
pytest
```

Tasks are stored in `tasks.json` by default. Pass `--file path/to/tasks.json` before a subcommand to use another file.
