from django.db import models
from django.conf import settings

class RevisionRecord(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Черновик"
        REVIEW = "review", "На валидации"
        CHANGES = "changes", "На доработке"
        VALIDATED = "validated", "Валидирована"
        PUBLISHED = "published", "Опубликована"
        ARCHIVED = "archived", "Архивная"
        BLOCKED = "blocked", "Заблокирована"
    namespace = models.CharField(max_length=32)
    material_id = models.PositiveBigIntegerField()
    version = models.CharField(max_length=40)
    status = models.CharField(max_length=16, choices=Status.choices, default=Status.DRAFT)
    restored_from = models.ForeignKey('self', null=True, blank=True, on_delete=models.PROTECT, related_name='restorations')
    snapshot = models.JSONField(default=dict)
    changelog_internal = models.TextField()
    changelog_public = models.TextField(blank=True)
    review_notes = models.TextField(blank=True)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL, related_name="+")
    reviewer = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL, related_name="+")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    validated_at = models.DateTimeField(null=True, blank=True)
    published_at = models.DateTimeField(null=True, blank=True)
    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["namespace","material_id","version"], name="unique_material_revision"),
            models.UniqueConstraint(fields=["namespace","material_id"], condition=models.Q(status="published"), name="one_published_material_revision"),
        ]
        ordering = ["-created_at"]
        permissions = [("validate_revisionrecord", "Может валидировать редакцию"), ("publish_revisionrecord", "Может публиковать редакцию"), ("block_revisionrecord", "Может блокировать редакцию"), ("unblock_revisionrecord", "Может снимать клиническую блокировку"), ("restore_archived_material", "Может восстанавливать архивный материал")]
    def __str__(self):
        return f"{self.namespace}:{self.material_id} v{self.version}"


class RevisionEvent(models.Model):
    revision = models.ForeignKey(RevisionRecord, on_delete=models.PROTECT, related_name="events")
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    previous_status = models.CharField(max_length=16, blank=True)
    new_status = models.CharField(max_length=16)
    def get_new_status_display(self):
        return dict(RevisionRecord.Status.choices).get(self.new_status,self.new_status)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        ordering = ["created_at", "pk"]

class MaterialBlockEvent(models.Model):
    namespace = models.CharField(max_length=32)
    material_id = models.PositiveBigIntegerField()
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    reason = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)


class MaterialVisibilityEvent(models.Model):
    namespace = models.CharField(max_length=32)
    material_id = models.PositiveBigIntegerField()
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    previous_visibility = models.CharField(max_length=16)
    new_visibility = models.CharField(max_length=16)
    reason = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    class Meta:
        permissions = [("manage_material_visibility", "Может управлять административной видимостью"), ("archive_material", "Может архивировать материал")]
