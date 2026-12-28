# windows-task-xml-audit

Read-only structural checker for exported Windows Task Scheduler XML. It validates the Task root, Actions, and required Command/ClassId values. It never registers a task, changes settings, or runs an action.

## Requirements

Python 3.11 or newer. Standard library only.

## Usage

```powershell
python task_xml_audit.py exported-task.xml
python task_xml_audit.py exported-task.xml --json
```

The Windows Task Scheduler namespace is required; default namespaces and explicit prefixes are both supported. XML files are parsed from their original bytes, so standard XML encodings such as UTF-8 and UTF-16 are detected from the BOM or declaration. Actions and their required fields must appear as direct children in the expected structure. This is a focused structure check, not a full Windows task schema validator. Exit codes: 0 valid, 1 findings, 2 unreadable file.

## Tests

```powershell
python -m unittest -v
```

## License

MIT. See [LICENSE](LICENSE).
