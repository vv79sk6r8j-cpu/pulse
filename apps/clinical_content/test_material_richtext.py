from django.test import SimpleTestCase
from wagtail.admin.rich_text.converters.contentstate import ContentstateConverter


class MaterialRichTextTests(SimpleTestCase):
    def test_material_link_roundtrip(self):
        converter = ContentstateConverter(features=["pulse-material"])
        source = '<p><a linktype="pulse-material" namespace="calculators" id="42">SOFA</a></p>'
        state = converter.from_database_format(source)
        restored = converter.to_database_format(state)
        self.assertIn('linktype="pulse-material"', restored)
        self.assertIn('namespace="calculators"', restored)
        self.assertIn('id="42"', restored)
        self.assertIn('>SOFA</a>', restored)
