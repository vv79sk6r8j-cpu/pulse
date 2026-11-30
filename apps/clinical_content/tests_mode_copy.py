from django.test import SimpleTestCase
from .mode_copy import transfer_blocks

class ModeCopyTests(SimpleTestCase):
    def test_copy_and_move(self):
        original={"clinical":[{"type":"group","id":"a","value":{"content":[{"type":"text","id":"b","value":"hello"}]}}],"study":[{"type":"text","id":"c","value":"existing"}]}
        copied=transfer_blocks(original,"clinical","study")
        self.assertEqual(len(copied["study"]),2)
        self.assertNotEqual(copied["study"][1]["id"],"a")
        self.assertNotEqual(copied["study"][1]["value"]["content"][0]["id"],"b")
        copied["study"][1]["value"]["content"][0]["value"]="changed"
        self.assertEqual(original["clinical"][0]["value"]["content"][0]["value"],"hello")
        moved=transfer_blocks(original,"clinical","study",index=0,move=True,replace=True)
        self.assertEqual(moved["clinical"],[])
        self.assertEqual(len(moved["study"]),1)
