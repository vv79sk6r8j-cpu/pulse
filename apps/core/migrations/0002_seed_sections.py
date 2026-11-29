from django.db import migrations

def seed(apps, schema_editor):
    Section = apps.get_model("core", "Section")
    for position, (key, title) in enumerate([
        ("home", "Главная"), ("clinical_content", "Теория"),
        ("calculators", "Шкалы и расчёты"), ("pocus", "POCUS"),
        ("documents", "Документы"), ("references", "Справочники"),
    ]):
        Section.objects.get_or_create(key=key, defaults={"title":title,"position":position,"enabled":True})

class Migration(migrations.Migration):
    dependencies = [("core", "0001_initial")]
    operations = [migrations.RunPython(seed, migrations.RunPython.noop)]
