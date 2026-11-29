"""Run normally and with python -O: dataset gates must survive optimization."""
import copy
import unittest

from scripts.assemble_training_bundle import canonical
from scripts import prepare_reviewed_seed, repair_eval_v5


class DatasetValidationTests(unittest.TestCase):
    def setUp(self):
        self.row = {"messages": [
            {"role": "user", "content": "Show a tarp shelter."},
            {"role": "assistant", "content": "Drape the tarp over a supported ridge."},
        ]}

    def test_valid_conversation_preserved(self):
        self.assertEqual(canonical(self.row), self.row)

    def test_invalid_conversations_rejected(self):
        invalid = [{"messages": []}]
        for role in ("assistant", "tool"):
            row = copy.deepcopy(self.row)
            row["messages"][0]["role"] = role
            invalid.append(row)
        row = copy.deepcopy(self.row)
        row["messages"].insert(1, {"role": "user", "content": "Extra user turn"})
        invalid.append(row)
        for content in (None, "", "   ", "TEACHER-ONLY FACT PACK", "Source S01"):
            row = copy.deepcopy(self.row)
            row["messages"][1]["content"] = content
            invalid.append(row)
        row = copy.deepcopy(self.row)
        row["messages"][1]["tool_calls"] = [{"id": "unexpected-tool"}]
        invalid.append(row)
        row = copy.deepcopy(self.row)
        row["tools"] = [{"type": "function"}]
        invalid.append(row)
        for row in invalid:
            with self.subTest(row=row), self.assertRaises(ValueError):
                canonical(row)

    def test_missing_edit_targets_fail(self):
        for module in (prepare_reviewed_seed, repair_eval_v5):
            with self.subTest(module=module.__name__), self.assertRaises(ValueError):
                module.replace("unchanged", "absent target", "replacement")
            self.assertEqual(module.replace("old", "old", "new"), "new")

    def test_diagram_count_enforced(self):
        for edit in (prepare_reviewed_seed.diagram, repair_eval_v5.art):
            for text in ("no diagram", "```text\none\n```\n```text\ntwo\n```"):
                with self.subTest(edit=edit.__name__, text=text), self.assertRaises(ValueError):
                    edit(text, "replacement")
            self.assertIn("replacement", edit("```text\none\n```", "replacement"))


if __name__ == "__main__":
    unittest.main()
