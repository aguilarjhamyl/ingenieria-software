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

sql = """
DROP TRIGGER IF EXISTS trigger_calcular_riesgo_reporte ON reporte_incidente_escolar;
DROP TRIGGER IF EXISTS trigger_crear_alerta_riesgo ON reporte_incidente_escolar;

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
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_calcular_riesgo_reporte
BEFORE INSERT ON reporte_incidente_escolar
FOR EACH ROW
EXECUTE FUNCTION calcular_nivel_riesgo_reporte();

CREATE OR REPLACE FUNCTION crear_alerta_riesgo()
RETURNS TRIGGER AS $$
DECLARE
    v_requiere_accion BOOLEAN;
    v_nivel_nro INTEGER;
BEGIN
    SELECT requiere_accion_inmediata, nro_riesgo INTO v_requiere_accion, v_nivel_nro
    FROM nivel_riesgo WHERE id_riesgo = NEW.nivel_riesgo_fk;
    
    IF v_requiere_accion THEN
        INSERT INTO alerta_riesgo (id_reporte, id_usuario_destino, nivel_riesgo, mensaje_alerta, prioridad)
        SELECT 
            NEW.id_reporte,
            id_usuario,
            NEW.nivel_riesgo_fk,
            'ALERTA: Incidente de nivel ' || nr.nombre_riesgo || E'\n' ||
            'Estudiante: ' || NEW.nombres_estudiante || E'\n' ||
            'Tipo: ' || (SELECT nombre FROM tipo_incidente WHERE id_tipo_incidente = NEW.id_tipo_incidente) || E'\n' ||
            'Curso: ' || (SELECT nombre_completo FROM curso WHERE id_curso = NEW.id_curso),
            CASE WHEN v_nivel_nro >= 4 THEN 5 ELSE 3 END
        FROM usuario u
        CROSS JOIN nivel_riesgo nr
        WHERE u.id_rol IN (1, 2) AND nr.id_riesgo = NEW.nivel_riesgo_fk
        LIMIT 1;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_crear_alerta_riesgo
AFTER INSERT ON reporte_incidente_escolar
FOR EACH ROW
EXECUTE FUNCTION crear_alerta_riesgo();
"""

cur.execute(sql)
print("Triggers recreados correctamente (cálculo BEFORE, alerta AFTER).")
cur.close()
conn.close()