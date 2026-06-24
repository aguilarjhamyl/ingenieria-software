import os, sys, django, psycopg2
sys.path.append(os.path.dirname(__file__))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'backend.settings')
django.setup()
from django.conf import settings

db = settings.DATABASES['default']
test_db_name = db['TEST']['NAME']

conn = psycopg2.connect(
    dbname=test_db_name,
    user=db['USER'],
    password=db['PASSWORD'],
    host=db['HOST'],
    port=db['PORT']
)
conn.autocommit = True
cur = conn.cursor()

# 1. Verificar que la función existe y su código
cur.execute("SELECT proname, prosrc FROM pg_proc WHERE proname = 'calcular_nivel_riesgo_reporte';")
func = cur.fetchone()
if func:
    print(f"Función encontrada: {func[0]}")
    print("Código de la función:\n", func[1][:500])  # primeros 500 caracteres
else:
    print("ERROR: No existe la función calcular_nivel_riesgo_reporte")

# 2. Verificar el trigger
cur.execute("SELECT tgname, tgtype, tgrelid::regclass FROM pg_trigger WHERE tgname = 'trigger_calcular_riesgo_reporte';")
trig = cur.fetchone()
if trig:
    print(f"Trigger encontrado: {trig[0]}, tipo: {trig[1]} (7 = BEFORE INSERT), tabla: {trig[2]}")
else:
    print("ERROR: No existe el trigger")

# 3. Probar inserción manual
cur.execute("SELECT id_curso FROM curso WHERE nro_grado=1 AND paralelo='A' LIMIT 1;")
curso_id = cur.fetchone()[0]
cur.execute("SELECT id_tipo_incidente FROM tipo_incidente WHERE nombre='Amenaza' LIMIT 1;")
tipo_id = cur.fetchone()[0]
cur.execute("SELECT id_frecuencia FROM frecuencia WHERE nombre_frecuencia='Segunda vez o mas' LIMIT 1;")
freq_id = cur.fetchone()[0]

cur.execute("""
    INSERT INTO reporte_incidente_escolar 
    (nombres_estudiante, id_curso, id_tipo_incidente, id_frecuencia)
    VALUES (%s, %s, %s, %s)
    RETURNING puntaje_riesgo_calculado, nivel_riesgo_fk;
""", ('Diagnostico', curso_id, tipo_id, freq_id))
row = cur.fetchone()
print(f"Resultado inserción: puntaje={row[0]}, riesgo_id={row[1]}")

cur.close()
conn.close()