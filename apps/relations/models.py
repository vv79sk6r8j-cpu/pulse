from django.db import models
class ArticleCalculatorLink(models.Model):
    article = models.ForeignKey("clinical_content.Article", on_delete=models.CASCADE, related_name="calculator_links")
    calculator = models.ForeignKey("calculators.Calculator", on_delete=models.CASCADE, related_name="article_links")
    class Kind(models.TextChoices):
        RELATED = "related", "Связанный инструмент"
        ASSESSMENT = "assessment", "Клиническая оценка"
        CALCULATION = "calculation", "Расчёт"
        MONITORING = "monitoring", "Мониторинг"

    kind = models.CharField(max_length=20, choices=Kind.choices, default=Kind.RELATED)
    position = models.PositiveIntegerField(default=0)
    visible = models.BooleanField(default=True)
    description = models.TextField(blank=True, default="")

    class Meta:
        ordering = ["position", "pk"]
        constraints = [models.UniqueConstraint(fields=["article", "calculator"], name="unique_article_calculator")]
    def __str__(self):
        return f"{self.article} ↔ {self.calculator}"

class SlugHistory(models.Model):
    namespace = models.CharField(max_length=32)
    slug = models.SlugField(max_length=100)
    material_id = models.PositiveBigIntegerField()
    class Meta:
        constraints = [models.UniqueConstraint(fields=["namespace","slug"], name="unique_material_old_slug")]

from .editorial import RevisionRecord, RevisionEvent

from .editorial import MaterialBlockEvent

from .editorial import MaterialVisibilityEvent
