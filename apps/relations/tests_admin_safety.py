from django.test import SimpleTestCase
from importlib import import_module

class AdminSafetyTests(SimpleTestCase):
    def test_material_forms_exclude_workflow_fields(self):
        for app in ("calculators","clinical_content","documents","pocus","references"):
            viewset = import_module(f"apps.{app}.wagtail_hooks").MaterialViewSet
            self.assertEqual({panel.field_name for panel in viewset.panels}, {"slug","position"})
