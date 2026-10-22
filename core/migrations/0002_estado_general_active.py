from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('core', '0001_initial'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunSQL(
                    'ALTER TABLE estado_general ADD COLUMN IF NOT EXISTS activo BOOLEAN NOT NULL DEFAULT TRUE;',
                    'ALTER TABLE estado_general DROP COLUMN IF EXISTS activo;',
                ),
            ],
            state_operations=[
                migrations.AddField(
                    model_name='estadogeneral',
                    name='activo',
                    field=models.BooleanField(default=True),
                ),
            ],
        ),
    ]
