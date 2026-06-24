from django.db import migrations, models

class Migration(migrations.Migration):
    dependencies = [('reportes', '0001_initial')]
    operations = [
        migrations.AlterField(
            model_name='curso',
            name='nombre_completo',
            field=models.CharField(editable=False, max_length=50),
        ),
    ]