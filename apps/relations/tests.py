from django.test import TestCase
from apps.calculators.models import Calculator
from apps.clinical_content.models import Article
from .models import ArticleCalculatorLink
class MaterialTests(TestCase):
    def test_reverse_relation(self):
        article = Article.objects.get(slug="pe")
        calculator = Calculator.objects.get(slug="sofa")
        link = ArticleCalculatorLink.objects.create(article=article, calculator=calculator)
        self.assertEqual(article.calculator_links.get(), link)
        self.assertEqual(calculator.article_links.get(), link)
    def test_unpublished(self):
        Calculator.objects.filter(slug="gcs").update(published=False)
        self.assertEqual(self.client.get("/calculators/gcs/").status_code, 404)
