from django.db import migrations, models
class Migration(migrations.Migration):
    dependencies = [("relations","0006_revisionevent")]
    operations = [
        migrations.AlterField("revisionrecord","status",models.CharField(max_length=16,choices=[("draft","Черновик"),("review","На валидации"),("changes","На доработке"),("validated","Валидирована"),("published","Опубликована"),("archived","Архивная"),("blocked","Заблокирована")],default="draft")),
        migrations.AlterModelOptions("revisionrecord",options={"ordering":["-created_at"],"permissions":[("validate_revisionrecord","Может валидировать редакцию"),("publish_revisionrecord","Может публиковать редакцию"),("block_revisionrecord","Может блокировать редакцию"),("unblock_revisionrecord","Может снимать клиническую блокировку")]}),
    ]
