from apps.relations.base import Material

class Calculator(Material):
    def material_card_link(self):
        from django.urls import reverse
        from django.utils.html import format_html
        return format_html('<a href="{}">Карточка материала</a>', reverse("pulse_material_card",args=[self._meta.app_label,self.pk]))
    material_card_link.short_description = "Редакции"


from django.db import models
from django.core.validators import RegexValidator

class CalculatorArtifact(models.Model):
    calculator = models.ForeignKey(Calculator, on_delete=models.PROTECT, related_name="artifacts")
    sha256 = models.CharField(max_length=64, validators=[RegexValidator(r"^[0-9a-f]{64}$")])
    git_commit = models.CharField(max_length=40, validators=[RegexValidator(r"^[0-9a-f]{40}$")])
    ci_run = models.PositiveBigIntegerField()
    source_sha256 = models.CharField(max_length=64, blank=True, default="", validators=[RegexValidator(r"^[0-9a-f]{64}$")])
    source_text = models.TextField(blank=True, default="")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["calculator","sha256","git_commit"],name="calculator_artifact_unique")]


class CandidateBuildRequest(models.Model):
    revision = models.OneToOneField("relations.RevisionRecord", on_delete=models.CASCADE)
    request_id = models.CharField(max_length=32, unique=True)
    source_sha256 = models.CharField(max_length=64)
    candidate_identity = models.CharField(max_length=64, blank=True, default="")
    updated_at = models.DateTimeField(auto_now=True)
