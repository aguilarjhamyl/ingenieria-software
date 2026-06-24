import os
import sys
import django

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()

from django.conf import settings
import psycopg2

# Obtener configuración de la base de desarrollo
db = settings.DATABASES['default']
test_db_name = db['TEST']['NAME']  # 'test_sis_psicoemocional'

# Conectar directamente a la base de pruebas
conn = psycopg2.connect(
    dbname=test_db_name,
    user=db['USER'],
    password=db['PASSWORD'],
    host=db['HOST'],
    port=db['PORT']
)
conn.autocommit = True
cursor = conn.cursor()

# 1. Eliminar trigger si existe
cursor.execute("DROP TRIGGER IF EXISTS trigger_calcular_riesgo_reporte ON reporte_incidente_escolar;")
print("Trigger eliminado (si existía).")

# 2. Crear trigger BEFORE INSERT
cursor.execute("""
    CREATE TRIGGER trigger_calcular_riesgo_reporte
    BEFORE INSERT ON reporte_incidente_escolar
    FOR EACH ROW
    EXECUTE FUNCTION calcular_nivel_riesgo_reporte();
""")
print("Trigger creado como BEFORE INSERT.")

# 3. Verificar
cursor.execute("""
    SELECT tgname, tgtype 
    FROM pg_trigger 
    WHERE tgname = 'trigger_calcular_riesgo_reporte';
""")
row = cursor.fetchone()
if row:
    print(f"Trigger confirmado: {row[0]}, tipo {row[1]} (7 = BEFORE INSERT)")
else:
    print("ERROR: No se encontró el trigger.")

cursor.close()
conn.close()