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

# 1. Eliminar trigger y función existentes
cur.execute("DROP TRIGGER IF EXISTS trigger_calcular_riesgo_reporte ON reporte_incidente_escolar;")
cur.execute("DROP FUNCTION IF EXISTS calcular_nivel_riesgo_reporte();")

# 2. Crear la función (versión BEFORE TRIGGER)
cur.execute("""
CREATE OR REPLACE FUNCTION calcular_nivel_riesgo_reporte()
RETURNS TRIGGER AS $$
DECLARE
    v_puntaje INTEGER := 0;
    v_id_riesgo INTEGER;
    v_tipo_base INTEGER;
    v_frec_ponderacion INTEGER;
BEGIN
    SELECT nivel_riesgo_base INTO v_tipo_base
    FROM tipo_incidente WHERE id_tipo_incidente = NEW.id_tipo_incidente;
    
    v_puntaje := COALESCE(v_tipo_base, 0);
    
    SELECT COALESCE(ponderacion, 0) INTO v_frec_ponderacion
    FROM frecuencia WHERE id_frecuencia = NEW.id_frecuencia;
    
    v_puntaje := v_puntaje + v_frec_ponderacion;
    
    NEW.puntaje_riesgo_calculado := v_puntaje;
    
    SELECT id_riesgo INTO v_id_riesgo
    FROM nivel_riesgo
    WHERE puntaje_minimo <= v_puntaje AND puntaje_maximo >= v_puntaje
    LIMIT 1;
    
    IF v_id_riesgo IS NULL THEN
        SELECT id_riesgo INTO v_id_riesgo FROM nivel_riesgo WHERE nro_riesgo = 3;
    END IF;
    
    NEW.nivel_riesgo_fk := v_id_riesgo;
    
    -- Crear alerta si es necesario
    IF EXISTS (SELECT 1 FROM nivel_riesgo WHERE id_riesgo = v_id_riesgo AND requiere_accion_inmediata = TRUE) THEN
        INSERT INTO alerta_riesgo (id_reporte, id_usuario_destino, nivel_riesgo, mensaje_alerta, prioridad)
        SELECT 
            NEW.id_reporte,
            id_usuario,
            v_id_riesgo,
            'ALERTA: Incidente de nivel ' || nr.nombre_riesgo || E'\n' ||
            'Estudiante: ' || NEW.nombres_estudiante || E'\n' ||
            'Tipo: ' || (SELECT nombre FROM tipo_incidente WHERE id_tipo_incidente = NEW.id_tipo_incidente) || E'\n' ||
            'Curso: ' || (SELECT nombre_completo FROM curso WHERE id_curso = NEW.id_curso),
            CASE WHEN nr.nro_riesgo >= 4 THEN 5 ELSE 3 END
        FROM usuario u
        CROSS JOIN nivel_riesgo nr
        WHERE u.id_rol IN (1, 2) AND nr.id_riesgo = v_id_riesgo
        LIMIT 1;
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
""")

# 3. Crear el trigger BEFORE INSERT
cur.execute("""
CREATE TRIGGER trigger_calcular_riesgo_reporte
BEFORE INSERT ON reporte_incidente_escolar
FOR EACH ROW
EXECUTE FUNCTION calcular_nivel_riesgo_reporte();
""")

print("Función y trigger recreados correctamente.")

# 4. Probar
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
""", ('PruebaFinal', curso_id, tipo_id, freq_id))
row = cur.fetchone()
print(f"Verificación final: puntaje={row[0]}, riesgo_id={row[1]}")

cur.close()
conn.close()