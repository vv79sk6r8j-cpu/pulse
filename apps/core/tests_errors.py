from django.test import TestCase, override_settings

@override_settings(DEBUG=False)
class ErrorPageTests(TestCase):
    def test_missing_page(self):
        response = self.client.get("/missing-pulse-page/")
        self.assertContains(response, "У этой страницы нет пульса", status_code=404)
        self.assertTemplateUsed(response, "404.html")
