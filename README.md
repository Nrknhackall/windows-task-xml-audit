# windows-task-xml-audit

Read-only structural checker for exported Windows Task Scheduler XML. It validates the Task root, Actions, and required Command/ClassId values. It never registers a task, changes settings, or runs an action.

## Requirements

Python 3.11 or newer. Standard library only.

## Usage

```powershell
python task_xml_audit.py exported-task.xml
python task_xml_audit.py exported-task.xml --json
```

Namespace prefixes are handled by local element names. This is a focused structure check, not a full Windows task schema validator. Exit codes: 0 valid, 1 findings, 2 unreadable file.

## Tests

```powershell
python -m unittest -v
```

## License

MIT. See [LICENSE](LICENSE).
