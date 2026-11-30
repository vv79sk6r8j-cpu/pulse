from django.core.exceptions import ValidationError
from django.test import SimpleTestCase
from .source_drafts import guard_source_edit


class SourceDraftTests(SimpleTestCase):
    def test_source_invalidates_pin_even_if_submitted_again(self):
        pin = {"sha256": "a" * 64, "git_commit": "b" * 40}
        previous = {"calculator_artifact": pin}
        draft = guard_source_edit(previous, {**previous, "calculator_source_draft": "export const x = 1;"})
        self.assertIsNone(draft["calculator_artifact"])
        self.assertIsNone(guard_source_edit(draft, {**draft, "calculator_artifact": pin})["calculator_artifact"])
        with self.assertRaises(ValidationError):
            guard_source_edit(draft, previous)

    def test_invalid_source(self):
        for value in (None, "", " ", "x" * 100001):
            with self.assertRaises(ValidationError):
                guard_source_edit({}, {"calculator_source_draft": value})

    def test_text_only_change_keeps_pin(self):
        snapshot = {"calculator_artifact": {"sha256": "a" * 64}}
        self.assertEqual(guard_source_edit(snapshot, snapshot), snapshot)
