from django.db import migrations


FORWARD_SQL = """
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
    WHERE activo IS TRUE
      AND puntaje_minimo <= v_puntaje
      AND puntaje_maximo >= v_puntaje
    ORDER BY nro_riesgo
    LIMIT 1;

    IF v_id_riesgo IS NULL THEN
        SELECT id_riesgo INTO v_id_riesgo
        FROM nivel_riesgo
        WHERE activo IS TRUE
        ORDER BY nro_riesgo
        LIMIT 1;
    END IF;

    NEW.nivel_riesgo_fk := v_id_riesgo;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trigger_calcular_riesgo_reporte
    ON reporte_incidente_escolar;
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
    SELECT requiere_accion_inmediata, nro_riesgo
    INTO v_requiere_accion, v_nivel_nro
    FROM nivel_riesgo
    WHERE id_riesgo = NEW.nivel_riesgo_fk;

    IF COALESCE(v_requiere_accion, FALSE) THEN
        INSERT INTO alerta_riesgo (
            id_reporte,
            id_usuario_destino,
            nivel_riesgo,
            mensaje_alerta,
            prioridad
        )
        SELECT
            NEW.id_reporte,
            u.id_usuario,
            NEW.nivel_riesgo_fk,
            'ALERTA: Incidente de nivel ' || nr.nombre_riesgo || E'\\n' ||
            'Estudiante: ' || NEW.nombres_estudiante || E'\\n' ||
            'Tipo: ' || (
                SELECT nombre
                FROM tipo_incidente
                WHERE id_tipo_incidente = NEW.id_tipo_incidente
            ) || E'\\n' ||
            'Curso: ' || (
                SELECT nombre_completo
                FROM curso
                WHERE id_curso = NEW.id_curso
            ),
            CASE WHEN v_nivel_nro >= 4 THEN 5 ELSE 3 END
        FROM usuario u
        JOIN rol r ON r.id_rol = u.id_rol
        CROSS JOIN nivel_riesgo nr
        WHERE u.estado IS TRUE
          AND r.activo IS TRUE
          AND r.nombre_rol IN ('Administrador', 'Director')
          AND nr.id_riesgo = NEW.nivel_riesgo_fk;
    END IF;

    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trigger_crear_alerta_riesgo
    ON reporte_incidente_escolar;
CREATE TRIGGER trigger_crear_alerta_riesgo
    AFTER INSERT ON reporte_incidente_escolar
    FOR EACH ROW
    EXECUTE FUNCTION crear_alerta_riesgo();
"""

REVERSE_SQL = """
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
    WHERE puntaje_minimo <= v_puntaje
      AND puntaje_maximo >= v_puntaje
    LIMIT 1;

    IF v_id_riesgo IS NULL THEN
        SELECT id_riesgo INTO v_id_riesgo
        FROM nivel_riesgo
        WHERE nro_riesgo = 3;
    END IF;

    NEW.nivel_riesgo_fk := v_id_riesgo;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
"""


class Migration(migrations.Migration):
    dependencies = [
        ('reportes', '0004_catalogs_active'),
    ]

    operations = [
        migrations.RunSQL(FORWARD_SQL, REVERSE_SQL),
    ]
