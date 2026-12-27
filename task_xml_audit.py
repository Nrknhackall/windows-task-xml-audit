"""Inspect exported Windows Task Scheduler XML without registering or running it."""
from __future__ import annotations

import argparse
import json
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

NAMESPACE = "http://schemas.microsoft.com/windows/2004/02/mit/task"


def local(tag: str) -> str:
    return tag.rsplit("}", 1)[-1]


def children(element: ET.Element, name: str) -> list[ET.Element]:
    expected = f"{{{NAMESPACE}}}{name}"
    return [item for item in element if item.tag == expected]


def audit(text: str) -> list[str]:
    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        return [f"invalid XML: {exc}"]
    if local(root.tag) != "Task":
        return ["document root must be Task"]
    if root.tag != f"{{{NAMESPACE}}}Task":
        return ["Task must use the Windows Task Scheduler namespace"]
    findings: list[str] = []
    actions = children(root, "Actions")
    if not actions:
        findings.append("Task is missing Actions element")
    elif len(actions) > 1:
        findings.append("Task must contain only one Actions element")
    elif not children(actions[0], "Exec") and not children(actions[0], "ComHandler"):
        findings.append("Actions must contain an Exec or ComHandler action")
    else:
        action_nodes = actions[0]
        for index, exec_node in enumerate(children(action_nodes, "Exec"), start=1):
            command = next((item.text for item in children(exec_node, "Command")), None)
            if not command or not command.strip():
                findings.append(f"Exec action {index} is missing a Command")
        for index, com in enumerate(children(action_nodes, "ComHandler"), start=1):
            class_id = next((item.text for item in children(com, "ClassId")), None)
            if not class_id or not class_id.strip():
                findings.append(f"ComHandler action {index} is missing a ClassId")
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit exported Task Scheduler XML without registering or running tasks.")
    parser.add_argument("file", type=Path)
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    try:
        text = args.file.read_text(encoding="utf-8")
    except (OSError, UnicodeError) as exc:
        print(f"ERROR: cannot read task XML: {exc}", file=sys.stderr)
        return 2
    findings = audit(text)
    if args.json:
        print(json.dumps({"file": str(args.file), "findings": findings, "valid": not findings}, ensure_ascii=False, indent=2))
    elif findings:
        for finding in findings:
            print(f"ERROR: {finding}")
    else:
        print("OK: Task XML root and action structure are valid")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
