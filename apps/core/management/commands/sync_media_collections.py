from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from wagtail.models import Collection

class Command(BaseCommand):
    help = "Создать стандартные коллекции медиатеки PULSE без перемещения существующих файлов"

    @transaction.atomic
    def handle(self, *args, **options):
        root = Collection.get_first_root_node()
        if root is None:
            raise CommandError("Корневая коллекция Wagtail отсутствует")
        for name in ("PULSE — Клинические иллюстрации", "PULSE — Коммуникации", "PULSE — Фирменная графика", "PULSE — Документы"):
            if not root.get_children().filter(name=name).exists():
                root.add_child(name=name)
        self.stdout.write(self.style.SUCCESS("Коллекции PULSE готовы"))
