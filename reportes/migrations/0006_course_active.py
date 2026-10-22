from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('reportes', '0005_active_risk_calculation'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunSQL(
                    'ALTER TABLE curso ADD COLUMN IF NOT EXISTS activo BOOLEAN NOT NULL DEFAULT TRUE;',
                    'ALTER TABLE curso DROP COLUMN IF EXISTS activo;',
                ),
            ],
            state_operations=[
                migrations.AddField(
                    model_name='curso',
                    name='activo',
                    field=models.BooleanField(default=True),
                ),
            ],
        ),
    ]
