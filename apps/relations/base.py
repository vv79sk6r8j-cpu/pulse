from django.db import models
class Material(models.Model):
    slug = models.SlugField(max_length=100, unique=True)
    title = models.CharField(max_length=250)
    legacy_key = models.CharField(max_length=100, unique=True, null=True, blank=True)
    published = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    position = models.PositiveIntegerField(default=0)
    class Meta:
        abstract = True
    def __str__(self):
        return self.title
