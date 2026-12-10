from django.conf import settings
from django.db import models

class Favorite(models.Model):
    class Kind(models.TextChoices):
        ARTICLE = "clinical_content", "Статья"
        CALCULATOR = "calculators", "Калькулятор"
        DOCUMENT = "documents", "Документ"
        POCUS = "pocus", "POCUS"
        ICD10 = "icd10", "МКБ-10"
        KES = "kes", "КЭС"

    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="favorites")
    kind = models.CharField(max_length=32, choices=Kind.choices)
    target_key = models.CharField(max_length=250)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at", "-pk"]
        constraints = [
            models.UniqueConstraint(fields=["user", "kind", "target_key"], name="favorite_unique_target"),
            models.CheckConstraint(condition=models.Q(kind__in=["clinical_content", "calculators", "documents", "pocus", "icd10", "kes"]) & ~models.Q(target_key=""), name="favorite_valid_target"),
        ]
