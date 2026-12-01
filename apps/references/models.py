from apps.relations.base import Material

class Reference(Material):
    def material_card_link(self):
        from django.urls import reverse
        from django.utils.html import format_html
        return format_html('<a href="{}">Карточка материала</a>', reverse("pulse_material_card",args=[self._meta.app_label,self.pk]))
    material_card_link.short_description = "Редакции"


from django.db import models
from django.core.exceptions import ValidationError


class ICD10Dataset(models.Model):
    revision = models.OneToOneField("relations.RevisionRecord", on_delete=models.PROTECT,
                                    related_name="icd10_dataset")
    source_url = models.URLField(max_length=1000)
    source_edition = models.CharField(max_length=250)
    effective_date = models.DateField(null=True, blank=True)
    source_sha256 = models.CharField(max_length=64)
    imported_at = models.DateTimeField(auto_now_add=True)
    import_report = models.JSONField(default=dict, blank=True)

    def clean(self):
        super().clean()
        if self.revision_id and self.revision.namespace != "references":
            raise ValidationError({"revision": "Expected a reference revision."})


class ICD10Identity(models.Model):
    key = models.CharField(max_length=150, unique=True)


class ICD10Node(models.Model):
    class Kind(models.TextChoices):
        CHAPTER = "chapter", "Класс"
        BLOCK = "block", "Блок"
        CATEGORY = "category", "Рубрика"
        SUBCATEGORY = "subcategory", "Подрубрика"

    dataset = models.ForeignKey(ICD10Dataset, on_delete=models.CASCADE, related_name="nodes")
    identity = models.ForeignKey(ICD10Identity, on_delete=models.PROTECT, related_name="versions")
    parent = models.ForeignKey("self", null=True, blank=True, on_delete=models.CASCADE,
                               related_name="children")
    code = models.CharField(max_length=80)
    normalized_code = models.CharField(max_length=80, db_index=True)
    title = models.CharField(max_length=500)
    kind = models.CharField(max_length=16, choices=Kind.choices)
    position = models.PositiveIntegerField(default=0)
    is_leaf = models.BooleanField(default=False)
    is_codable = models.BooleanField(default=False)
    notes = models.TextField(blank=True)
    inclusions = models.JSONField(default=list, blank=True)
    exclusions = models.JSONField(default=list, blank=True)
    cross_references = models.JSONField(default=list, blank=True)
    synonyms = models.JSONField(default=list, blank=True)

    class Meta:
        ordering = ["position", "pk"]
        constraints = [
            models.UniqueConstraint(fields=["dataset", "identity"], name="icd10_unique_identity_version"),
            models.UniqueConstraint(fields=["dataset", "normalized_code"],
                                    condition=models.Q(kind__in=["category", "subcategory"]),
                                    name="icd10_unique_diagnostic_code"),
            models.CheckConstraint(condition=models.Q(is_codable=False) |
                                   models.Q(kind__in=["category", "subcategory"]),
                                   name="icd10_codable_diagnostic_kind"),
        ]

    def clean(self):
        super().clean()
        if self.parent_id and self.parent.dataset_id != self.dataset_id:
            raise ValidationError({"parent": "Parent must belong to the same dataset."})
        if self.parent_id and self.parent_id == self.pk:
            raise ValidationError({"parent": "Node cannot be its own parent."})

    def __str__(self):
        return f"{self.code} — {self.title}"
