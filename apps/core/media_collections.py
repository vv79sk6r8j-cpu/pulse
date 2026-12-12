from django.db.models.signals import post_migrate
from django.dispatch import receiver

@receiver(post_migrate, dispatch_uid="pulse_seed_media_collections")
def seed_media_collections(sender, using, **kwargs):
    if sender.label != "core":
        return
    from django.db import transaction
    from wagtail.models import Collection
    with transaction.atomic(using=using):
        root = Collection.objects.using(using).select_for_update().filter(depth=1).first()
        if root is None:
            return
        for name in ("PULSE — Клинические иллюстрации", "PULSE — Коммуникации", "PULSE — Фирменная графика", "PULSE — Документы"):
            if not root.get_children().filter(name=name).exists():
                root.add_child(name=name)
