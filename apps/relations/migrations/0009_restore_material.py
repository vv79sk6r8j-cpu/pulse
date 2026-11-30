from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):
    dependencies = [("relations","0008_materialblockevent")]
    operations = [
        migrations.AddField("revisionrecord","restored_from",models.ForeignKey(null=True,blank=True,on_delete=django.db.models.deletion.PROTECT,related_name="restorations",to="relations.revisionrecord")),
        migrations.AlterModelOptions("revisionrecord",options={"ordering":["-created_at"],"permissions":[("validate_revisionrecord","Может валидировать редакцию"),("publish_revisionrecord","Может публиковать редакцию"),("block_revisionrecord","Может блокировать редакцию"),("unblock_revisionrecord","Может снимать клиническую блокировку"),("restore_archived_material","Может восстанавливать архивный материал")]}),
    ]
