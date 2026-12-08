from django.db import models, transaction
from django.core.exceptions import ValidationError
class Material(models.Model):
    slug = models.SlugField(max_length=100, unique=True)
    title = models.CharField(max_length=250)
    legacy_key = models.CharField(max_length=100, unique=True, null=True, blank=True)
    published = models.BooleanField(default=False)
    visibility = models.CharField(max_length=16, choices=[('normal','Обычный'),('hidden','Скрыт'),('archived','Архив')], default='normal')
    clinical_blocked = models.BooleanField(default=False)
    @property
    def effective_status(self):
        if self.clinical_blocked:
            return 'blocked'
        if self.visibility != 'normal':
            return self.visibility
        return 'available' if self.published else 'draft'
    @property
    def effective_status_label(self):
        return {"blocked": "Заблокирован", "hidden": "Скрыт",
                "archived": "Архив", "available": "Доступен",
                "draft": "Черновик"}.get(self.effective_status, self.effective_status)
    description = models.TextField(blank=True)
    position = models.PositiveIntegerField(default=0)
    def save(self, *args, **kwargs):
        from .models import SlugHistory
        with transaction.atomic():
            previous = type(self).objects.select_for_update().filter(pk=self.pk).first() if self.pk else None
            namespace = self._meta.app_label
            if SlugHistory.objects.filter(namespace=namespace, slug=self.slug).exclude(material_id=self.pk).exists():
                raise ValidationError({"slug": "Этот адрес зарезервирован историей другого материала."})
            super().save(*args, **kwargs)
            if previous and previous.published and previous.slug != self.slug:
                SlugHistory.objects.update_or_create(namespace=namespace, slug=previous.slug, defaults={"material_id": self.pk})
    class Meta:
        abstract = True
    def __str__(self):
        return self.title
