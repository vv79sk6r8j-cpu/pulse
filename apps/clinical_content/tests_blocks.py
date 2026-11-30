from django.test import SimpleTestCase
from apps.clinical_content.blocks import TheoryBlocks


class TheoryBlocksTests(SimpleTestCase):
    def test_independent_streams_share_schema(self):
        clinical = TheoryBlocks()
        study = TheoryBlocks()
        self.assertEqual(list(clinical.child_blocks), list(study.child_blocks))
        value = clinical.to_python([{"type": "heading", "value": {"text": "Алгоритм", "level": "h2"}}])
        cleaned = clinical.clean(value)
        self.assertEqual(clinical.get_prep_value(cleaned)[0]["value"]["text"], "Алгоритм")
        self.assertEqual(len(study.to_python([])), 0)
