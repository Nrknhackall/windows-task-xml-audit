import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from task_xml_audit import audit, main


VALID = '''<?xml version="1.0"?>
<Task xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <Triggers><LogonTrigger /></Triggers>
  <Actions><Exec><Command>notepad.exe</Command><Arguments>notes.txt</Arguments></Exec></Actions>
</Task>'''


class TaskXmlAuditTests(unittest.TestCase):
    def test_valid_namespaced_exec_task(self):
        self.assertEqual(audit(VALID), [])

    def test_wrong_root(self):
        self.assertTrue(any("root must be Task" in x for x in audit("<Other />")))

    def test_missing_actions_and_action_type(self):
        findings = audit("<Task><Actions /></Task>")
        self.assertTrue(any("Exec or ComHandler" in x for x in findings))

    def test_missing_exec_command_and_com_classid(self):
        findings = audit("<Task><Actions><Exec /><ComHandler /></Actions></Task>")
        self.assertTrue(any("missing a Command" in x for x in findings))
        self.assertTrue(any("missing a ClassId" in x for x in findings))

    def test_malformed_xml(self):
        self.assertTrue(any("invalid XML" in x for x in audit("<Task>")))

    def test_cli_json_and_missing_file(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "task.xml"
            path.write_text(VALID, encoding="utf-8")
            with patch("sys.stdout") as output:
                self.assertEqual(main([str(path), "--json"]), 0)
                self.assertTrue(json.loads("".join(call.args[0] for call in output.write.call_args_list))["valid"])
            self.assertEqual(main([str(Path(tmp) / "missing.xml")]), 2)


if __name__ == "__main__":
    unittest.main()
