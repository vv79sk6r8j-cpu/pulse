from django.db import models

class Section(models.Model):
    class Key(models.TextChoices):
        HOME = "home", "Главная"
        THEORY = "clinical_content", "Теория"
        CALCULATORS = "calculators", "Шкалы и расчёты"
        POCUS = "pocus", "POCUS"
        DOCUMENTS = "documents", "Документы"
        REFERENCES = "references", "Справочники"
    key = models.CharField(max_length=32, choices=Key.choices, unique=True)
    title = models.CharField(max_length=150)
    description = models.TextField(blank=True)
    icon = models.CharField(max_length=80, blank=True)
    position = models.PositiveIntegerField(default=0)
    enabled = models.BooleanField(default=False)
    show_in_navigation = models.BooleanField(default=True)
    class Meta:
        ordering = ["position", "key"]
        constraints = [models.CheckConstraint(condition=models.Q(key__in=["home","clinical_content","calculators","pocus","documents","references"]), name="core_section_valid_key")]
    def __str__(self):
        return self.title
