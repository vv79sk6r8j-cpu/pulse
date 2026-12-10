from django.db import migrations


def copy_links(apps, schema_editor):
    Legacy = apps.get_model("relations", "ArticleCalculatorLink")
    Link = apps.get_model("relations", "MaterialLink")
    db = schema_editor.connection.alias
    for old in Legacy.objects.using(db).all().iterator():
        Link.objects.using(db).get_or_create(
            source_namespace="calculators", source_id=old.calculator_id,
            target_namespace="clinical_content", target_id=old.article_id,
            defaults={"source_description": old.description,
                      "target_description": old.description,
                      "position": old.position, "visible": old.visible},
        )


class Migration(migrations.Migration):
    dependencies = [("relations", "0014_materiallink")]
    operations = [migrations.RunPython(copy_links, migrations.RunPython.noop)]
