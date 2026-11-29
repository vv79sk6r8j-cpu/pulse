from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [("relations","0004_revision_permissions")]
    operations = [
        migrations.RenameField("revisionrecord","changelog","changelog_internal"),
        migrations.AlterField("revisionrecord","changelog_internal",models.TextField()),
        migrations.AddField("revisionrecord","changelog_public",models.TextField(blank=True)),
    ]
