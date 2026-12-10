from django.db import models
class ArticleCalculatorLink(models.Model):
    article = models.ForeignKey("clinical_content.Article", on_delete=models.CASCADE, related_name="calculator_links")
    calculator = models.ForeignKey("calculators.Calculator", on_delete=models.CASCADE, related_name="article_links")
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


class MaterialLink(models.Model):
    NAMESPACES = [(key, key) for key in ("clinical_content", "calculators", "documents", "pocus", "references")]
    source_namespace = models.CharField(max_length=32, choices=NAMESPACES)
    source_id = models.PositiveBigIntegerField()
    target_namespace = models.CharField(max_length=32, choices=NAMESPACES)
    target_id = models.PositiveBigIntegerField()
    source_description = models.TextField(blank=True, default="")
    target_description = models.TextField(blank=True, default="")
    position = models.PositiveIntegerField(default=0)
    visible = models.BooleanField(default=True)

    class Meta:
        ordering = ["position", "pk"]
        constraints = [models.UniqueConstraint(fields=["source_namespace", "source_id", "target_namespace", "target_id"], name="unique_material_link"), models.CheckConstraint(condition=models.Q(source_namespace__lt=models.F("target_namespace")) | (models.Q(source_namespace=models.F("target_namespace")) & models.Q(source_id__lt=models.F("target_id"))), name="canonical_material_link")]

    def clean(self):
        from django.core.exceptions import ValidationError
        from django.apps import apps
        from .availability import MODELS
        for namespace, pk in ((self.source_namespace, self.source_id), (self.target_namespace, self.target_id)):
            if namespace not in MODELS or not apps.get_model(namespace, MODELS[namespace]).objects.filter(pk=pk).exists():
                raise ValidationError("Связанный материал отсутствует")
        if (self.source_namespace, self.source_id) >= (self.target_namespace, self.target_id):
            raise ValidationError("Нарушен канонический порядок связи")
