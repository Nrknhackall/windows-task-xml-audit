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
NS = "http://schemas.microsoft.com/windows/2004/02/mit/task"


class TaskXmlAuditTests(unittest.TestCase):
    def test_valid_namespaced_exec_task(self):
        self.assertEqual(audit(VALID), [])

    def test_utf16_xml_bom_and_declaration_are_supported(self):
        text = VALID.replace('<?xml version="1.0"?>', '<?xml version="1.0" encoding="UTF-16"?>')
        encoded = text.encode("utf-16")
        self.assertEqual(audit(encoded), [])
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "task.xml"
            path.write_bytes(encoded)
            with patch("sys.stdout") as output:
                self.assertEqual(main([str(path)]), 0)
                self.assertIn("OK:", "".join(call.args[0] for call in output.write.call_args_list))

    def test_wrong_root(self):
        self.assertTrue(any("root must be Task" in x for x in audit("<Other />")))

    def test_namespace_is_required_but_prefixes_are_supported(self):
        wrong_namespace = VALID.replace(
            "http://schemas.microsoft.com/windows/2004/02/mit/task", "urn:wrong"
        )
        self.assertTrue(any("namespace" in x for x in audit(wrong_namespace)))
        prefixed = VALID.replace(
            '<Task xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">',
            '<t:Task xmlns:t="http://schemas.microsoft.com/windows/2004/02/mit/task">',
        ).replace("</Task>", "</t:Task>").replace("<Triggers>", "<t:Triggers>").replace(
            "</Triggers>", "</t:Triggers>"
        ).replace("<LogonTrigger />", "<t:LogonTrigger />").replace(
            "<Actions>", "<t:Actions>"
        ).replace("</Actions>", "</t:Actions>").replace("<Exec>", "<t:Exec>").replace(
            "</Exec>", "</t:Exec>"
        ).replace("<Command>", "<t:Command>").replace("</Command>", "</t:Command>")
        self.assertEqual(audit(prefixed), [])

    def test_missing_actions_and_action_type(self):
        findings = audit(f'<Task xmlns="{NS}"><Actions /></Task>')
        self.assertTrue(any("Exec or ComHandler" in x for x in findings))

    def test_nested_actions_are_not_treated_as_task_actions(self):
        malformed = VALID.replace("<Actions>", "<Settings><Actions>").replace(
            "</Actions>", "</Actions></Settings>"
        )
        self.assertTrue(any("missing Actions" in x for x in audit(malformed)))

    def test_missing_exec_command_and_com_classid(self):
        findings = audit(f'<Task xmlns="{NS}"><Actions><Exec /><ComHandler /></Actions></Task>')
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
