from unittest import TestCase
from .icd10 import ICDEntry, normalize_code, validate_tree


class ICDTreeTests(TestCase):
    def setUp(self):
        self.root = ICDEntry("root", "I", "Class", "chapter")
        self.block = ICDEntry("block", "A00-A09", "Block", "block", "root")
        self.category = ICDEntry("a", "A00", "Category", "category", "block")
        self.child = ICDEntry("b", "A00.0", "Child", "subcategory", "a", True)

    def test_normalization(self):
        self.assertEqual(normalize_code(" а00.0 "), "A00.0")

    def test_leaf_and_codability_independent(self):
        standalone = ICDEntry("c", "A01", "Standalone", "category", "block", True)
        noncodable = ICDEntry("d", "A02", "Noncodable", "category", "block")
        deep = ICDEntry("e", "A00.01", "Deep", "subcategory", "b", True)
        self.assertEqual(validate_tree([self.root, self.block, self.category, self.child,
                                        standalone, noncodable, deep]), {"c", "d", "e"})
        self.assertTrue(self.child.is_codable)

    def test_missing_parent(self):
        with self.assertRaises(ValueError):
            validate_tree([self.root, self.child])

    def test_duplicate(self):
        with self.assertRaises(ValueError):
            validate_tree([self.root, self.root])

    def test_cycle(self):
        a = ICDEntry("a", "A00", "A", "category", "b")
        b = ICDEntry("b", "A00.0", "B", "subcategory", "a")
        with self.assertRaisesRegex(ValueError, "Cycle"):
            validate_tree([self.root, a, b])

    def test_duplicate_normalized_diagnostic_code(self):
        duplicate = ICDEntry("other", " а00.0 ", "Duplicate", "subcategory", "a", True)
        with self.assertRaises(ValueError):
            validate_tree([self.root, self.block, self.category, self.child, duplicate])

    def test_grouping_node_cannot_be_codable(self):
        block = ICDEntry("block", "A00-A09", "Block", "block", "root", True)
        with self.assertRaises(ValueError):
            validate_tree([self.root, block])
