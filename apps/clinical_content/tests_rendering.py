from io import BytesIO
from django.core.files.uploadedfile import SimpleUploadedFile
from django.template.loader import render_to_string
from django.test import TestCase
from PIL import Image
from wagtail.images import get_image_model
from wagtail.blocks import StructBlockValidationError
from apps.clinical_content.blocks import TheoryBlocks, TableBlock, AlgorithmBlock


class TheoryRenderingTests(TestCase):
    def test_all_blocks_roundtrip_and_render(self):
        buffer = BytesIO()
        Image.new("RGB", (20, 20)).save(buffer, "PNG")
        image = get_image_model().objects.create(title="Test", file=SimpleUploadedFile("test.png", buffer.getvalue(), content_type="image/png"))
        figure = dict(image=image.pk, alt="Alternative", caption="Caption", source="Test", license="Test")
        source = dict(title="Source", url="https://example.org", section="", checked_on="2026-11-30")
        panel = dict(title="Panel", content=[dict(type="text", value="<p>Nested</p>")])
        values = {
            "heading": dict(text="Heading", level="h2"),
            "text": "<p>Text</p>", "quote": "Quote", "list": ["Item"],
            "figure": figure, "notice": dict(title="Notice", body="<p>Body</p>", style="warning"),
            "expandable": dict(title="Expand", body="<p>Body</p>"),
            "checklist": dict(title="Check", items=["Item"]),
            "source_note": source, "formula": "x=1",
            "table": dict(title="Table", headers=["A"], rows=[["B"]]),
            "steps": dict(title="Steps", steps=[dict(title="Step", body="<p>Body</p>")]),
            "clinical_algorithm": dict(title="Algorithm", nodes=[dict(key="A", body="<p>Action</p>", branches=[dict(condition="Repeat", target="A")])]),
            "gallery": [figure], "video": dict(url="https://example.org/video.mp4", caption="Video"),
            "evidence": dict(recommendation="<p>Evidence</p>", strength="A", certainty="1", source=source),
            "material_link": dict(title="Unavailable", namespace="calculators", material_id=999999, description="Hidden"),
            "chart": dict(title="Chart", kind="line", x_label="X", y_label="Y", series=[dict(name="Series", points=[dict(x=1,y=2)])], source=source, alt="Chart description"),
            "group": panel, "tabs": [panel,panel], "columns": [panel,panel], "accordion": [panel],
        }
        stream = TheoryBlocks()
        self.assertEqual(set(values), set(stream.child_blocks))
        for kind, value in values.items():
            with self.subTest(kind=kind):
                cleaned = stream.clean(stream.to_python([dict(type=kind,value=value)]))
                restored = stream.to_python(stream.get_prep_value(cleaned))
                html = render_to_string("clinical_content/theory_block.html", {"block": restored[0]})
                self.assertNotIn("Неподдерживаемый блок", html)
                if kind == "material_link":
                    self.assertNotIn("Unavailable", html)
                else:
                    self.assertGreater(len(html.strip()), len("<section></section>"))

    def test_invalid_table_and_algorithm(self):
        table = TableBlock()
        with self.assertRaises(StructBlockValidationError):
            table.clean(table.to_python(dict(title="", headers=["A","B"], rows=[["A"]])))
        algorithm = AlgorithmBlock()
        with self.assertRaises(StructBlockValidationError):
            algorithm.clean(algorithm.to_python(dict(title="", nodes=[dict(key="A", body="<p>A</p>", branches=[dict(condition="Next",target="missing")])])))
