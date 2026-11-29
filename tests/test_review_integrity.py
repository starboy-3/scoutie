"""Approval must follow reviewed content, not its mutable row position."""
import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from scripts.assemble_training_bundle import read_reviewed_rows


class ReviewIntegrityTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "train.jsonl"
        self.rows = [{"messages": [{"role": "user", "content": "original"},
                                  {"role": "assistant", "content": "reviewed answer"}]},
                     {"messages": [{"role": "user", "content": "second"},
                                  {"role": "assistant", "content": "second answer"}]}]
        self.original = "".join(json.dumps(row) + "\n" for row in self.rows).encode()
        self.path.write_bytes(self.original)
        self.review = {"train_keep": [1], "reviewed_input_sha256": {
            "train": hashlib.sha256(self.original).hexdigest()}}

    def read(self):
        return read_reviewed_rows({"train": self.path}, self.review)

    def test_unchanged_content_passes(self):
        rows, hashes = self.read()
        self.assertEqual(rows["train"], self.rows)
        self.assertEqual(hashes[str(self.path)], self.review["reviewed_input_sha256"]["train"])

    def test_answer_substitution_rejected(self):
        self.path.write_bytes(self.original.replace(b"reviewed answer", b"unreviewed answer"))
        with self.assertRaisesRegex(ValueError, "content changed"):
            self.read()

    def test_reordered_rows_rejected(self):
        self.path.write_text("".join(json.dumps(row) + "\n" for row in reversed(self.rows)))
        with self.assertRaisesRegex(ValueError, "content changed"):
            self.read()

    def test_legacy_or_malformed_approval_rejected(self):
        for hashes in (None, {}, {"train": "bad"}, {"train": True}):
            self.review["reviewed_input_sha256"] = hashes
            with self.subTest(hashes=hashes), self.assertRaises(ValueError):
                self.read()

    def test_file_is_not_reopened_after_verification(self):
        with patch.object(Path, "read_bytes", side_effect=[self.original, b"tampered"]) as read:
            rows, _ = self.read()
        self.assertEqual(rows["train"], self.rows)
        self.assertEqual(read.call_count, 1)


if __name__ == "__main__":
    unittest.main()
