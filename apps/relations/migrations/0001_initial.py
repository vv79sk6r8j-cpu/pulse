from django.db import migrations, models
import django.db.models.deletion
class Migration(migrations.Migration):
    initial = True
    dependencies = [("clinical_content","0001_initial"),("calculators","0001_initial")]
    operations = [migrations.CreateModel(name="ArticleCalculatorLink", fields=[
        ("id",models.BigAutoField(auto_created=True,primary_key=True,serialize=False,verbose_name="ID")),
        ("article",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name="calculator_links",to="clinical_content.article")),
        ("calculator",models.ForeignKey(on_delete=django.db.models.deletion.CASCADE,related_name="article_links",to="calculators.calculator")),
    ],options={"constraints":[models.UniqueConstraint(fields=("article","calculator"),name="unique_article_calculator")]})]
