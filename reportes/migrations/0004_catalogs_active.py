from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ('reportes', '0003_fix_nombre_completo'),
    ]

    operations = [
        migrations.SeparateDatabaseAndState(
            database_operations=[
                migrations.RunSQL(
                    'ALTER TABLE nivel ADD COLUMN IF NOT EXISTS activo BOOLEAN NOT NULL DEFAULT TRUE;',
                    migrations.RunSQL.noop,
                ),
                migrations.RunSQL(
                    'ALTER TABLE frecuencia ADD COLUMN IF NOT EXISTS activo BOOLEAN NOT NULL DEFAULT TRUE;',
                    migrations.RunSQL.noop,
                ),
                migrations.RunSQL(
                    'ALTER TABLE nivel_riesgo ADD COLUMN IF NOT EXISTS activo BOOLEAN NOT NULL DEFAULT TRUE;',
                    migrations.RunSQL.noop,
                ),
            ],
            state_operations=[
                migrations.AddField(
                    model_name='nivel',
                    name='activo',
                    field=models.BooleanField(default=True),
                ),
                migrations.AddField(
                    model_name='frecuencia',
                    name='activo',
                    field=models.BooleanField(default=True),
                ),
                migrations.AddField(
                    model_name='nivelriesgo',
                    name='activo',
                    field=models.BooleanField(default=True),
                ),
            ],
        ),
    ]
