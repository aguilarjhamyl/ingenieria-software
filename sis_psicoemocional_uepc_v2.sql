-- =====================================================
-- SISTEMA PSICOEMOCIONAL UEPC v2 - POSTGRESQL
-- =====================================================

DROP DATABASE IF EXISTS sis_psicoemocional_uepc_v2;
CREATE DATABASE sis_psicoemocional_uepc_v2
WITH ENCODING='UTF8'
LC_COLLATE='C'
LC_CTYPE='C'
OWNER=postgres;
\c sis_psicoemocional_uepc_v2;

-- =====================================================
-- 1. EXTENSIONES
-- =====================================================
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";
CREATE EXTENSION IF NOT EXISTS "vector";

-- =====================================================
-- 2. TABLAS PRINCIPALES
-- =====================================================

-- Tabla: Rol
CREATE TABLE rol (
    id_rol SERIAL PRIMARY KEY,
    nombre_rol VARCHAR(50) NOT NULL UNIQUE,
    descripcion VARCHAR(255),
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla: Usuario
CREATE TABLE usuario (
    id_usuario SERIAL PRIMARY KEY,
    id_rol INTEGER NOT NULL,
    nombres VARCHAR(100) NOT NULL,
    ap_paterno VARCHAR(100),
    ap_materno VARCHAR(100),
    correo VARCHAR(150) UNIQUE NOT NULL,
    clave_hash VARCHAR(255) NOT NULL,
    telefono VARCHAR(20) UNIQUE,
    estado BOOLEAN DEFAULT TRUE,
    ultimo_acceso TIMESTAMP,
    fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_eliminacion TIMESTAMP,
    CONSTRAINT fk_usuario_rol FOREIGN KEY (id_rol) REFERENCES rol(id_rol)
);

-- Tabla: Nivel
CREATE TABLE nivel (
    id_nivel SERIAL PRIMARY KEY,
    nombre_nivel VARCHAR(50) NOT NULL UNIQUE,
    descripcion VARCHAR(255),
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla: Curso
CREATE TABLE curso (
    id_curso SERIAL PRIMARY KEY,
    id_nivel INTEGER NOT NULL,
    nro_grado INTEGER NOT NULL CHECK (nro_grado BETWEEN 1 AND 6),
    paralelo VARCHAR(2) NOT NULL CHECK (paralelo IN ('A', 'B', 'C', 'D')),
    codigo_curso VARCHAR(20) GENERATED ALWAYS AS (nro_grado::VARCHAR || paralelo) STORED,
    nombre_completo VARCHAR(50) GENERATED ALWAYS AS (
        CASE 
            WHEN id_nivel = 1 THEN 'Primaria ' || nro_grado::VARCHAR || '° "' || paralelo || '"'
            WHEN id_nivel = 2 THEN 'Secundaria ' || nro_grado::VARCHAR || '° "' || paralelo || '"'
            ELSE 'Curso ' || nro_grado::VARCHAR || '° "' || paralelo || '"'
        END
    ) STORED,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_curso_nivel FOREIGN KEY (id_nivel) REFERENCES nivel(id_nivel),
    CONSTRAINT uk_curso_grado_paralelo UNIQUE (nro_grado, paralelo, id_nivel)
);

-- Tabla: Tipo_incidente
CREATE TABLE tipo_incidente (
    id_tipo_incidente SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL UNIQUE,
    descripcion TEXT,
    nivel_riesgo_base INTEGER DEFAULT 0 CHECK (nivel_riesgo_base BETWEEN 0 AND 100),
    categoria VARCHAR(50),
    palabras_clave TEXT[],
    activo BOOLEAN DEFAULT TRUE,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla: Frecuencia
CREATE TABLE frecuencia (
    id_frecuencia SERIAL PRIMARY KEY,
    nombre_frecuencia VARCHAR(50) NOT NULL UNIQUE,
    descripcion VARCHAR(100),
    ponderacion INTEGER DEFAULT 0,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla: Nivel_riesgo
CREATE TABLE nivel_riesgo (
    id_riesgo SERIAL PRIMARY KEY,
    nombre_riesgo VARCHAR(50) NOT NULL UNIQUE,
    color_riesgo VARCHAR(7) NOT NULL,
    nro_riesgo INTEGER NOT NULL UNIQUE CHECK (nro_riesgo BETWEEN 1 AND 5),
    requiere_accion_inmediata BOOLEAN DEFAULT FALSE,
    puntaje_minimo INTEGER DEFAULT 0,
    puntaje_maximo INTEGER DEFAULT 100,
    CHECK (puntaje_minimo >= 0),
    CHECK (puntaje_maximo <= 100),
    CHECK (puntaje_minimo <= puntaje_maximo)
);

-- Tabla: Reporte_incidente_escolar
CREATE TABLE reporte_incidente_escolar (
    id_reporte SERIAL PRIMARY KEY,
    nombres_estudiante VARCHAR(200) NOT NULL,
    id_curso INTEGER NOT NULL,
    id_tipo_incidente INTEGER NOT NULL,
    id_frecuencia INTEGER NOT NULL,
    lugar VARCHAR(255),
    fecha_hora TIMESTAMP,
    titulo_reporte VARCHAR(200),
    descripcion_previa TEXT,
    puntaje_riesgo_calculado INTEGER,
    nivel_riesgo_fk INTEGER,
    embedding_descripcion VECTOR(384),
    ip_origen INET,
    user_agent TEXT,
    fecha_reporte TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_reporte_curso FOREIGN KEY (id_curso) REFERENCES curso(id_curso),
    CONSTRAINT fk_reporte_tipo FOREIGN KEY (id_tipo_incidente) REFERENCES tipo_incidente(id_tipo_incidente),
    CONSTRAINT fk_reporte_frecuencia FOREIGN KEY (id_frecuencia) REFERENCES frecuencia(id_frecuencia),
    CONSTRAINT fk_reporte_riesgo FOREIGN KEY (nivel_riesgo_fk) REFERENCES nivel_riesgo(id_riesgo)
);

-- Tabla: Detalle_incidente_escolar
CREATE TABLE detalle_incidente_escolar (
    id_detalle SERIAL PRIMARY KEY,
    id_reporte INTEGER NOT NULL,
    razon_principal VARCHAR(500) NOT NULL,
    descripcion_detalle TEXT NOT NULL,
    embedding_descripcion VECTOR(384),
    analisis_sentimiento JSONB,
    ruta_evidencia VARCHAR(500),
    nombre_archivo_evidencia VARCHAR(255),
    tipo_archivo_evidencia VARCHAR(50),
    tamanio_archivo_evidencia INTEGER,
    confirmacion_veracidad BOOLEAN NOT NULL DEFAULT FALSE,
    fecha_detalle TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_detalle_reporte FOREIGN KEY (id_reporte) REFERENCES reporte_incidente_escolar(id_reporte) ON DELETE CASCADE
);

-- Tabla: Analisis_facial_ia
CREATE TABLE analisis_facial_ia (
    id_analisis SERIAL PRIMARY KEY,
    id_curso INTEGER NOT NULL,
    nombres_estudiante VARCHAR(200),
    id_reporte INTEGER,
    emociones JSONB,
    afecto_predominante VARCHAR(50),
    reactividad_emocional DECIMAL(10,2),
    expresion_facial DECIMAL(10,2),
    puntaje_riesgo_emocional INTEGER DEFAULT 0,
    nivel_riesgo_detectado INTEGER,
    frames_analizados INTEGER,
    duracion_segundos INTEGER,
    metadata JSONB,
    fecha_analisis TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_analisis_curso FOREIGN KEY (id_curso) REFERENCES curso(id_curso),
    CONSTRAINT fk_analisis_reporte FOREIGN KEY (id_reporte) REFERENCES reporte_incidente_escolar(id_reporte) ON DELETE SET NULL,
    CONSTRAINT fk_analisis_riesgo FOREIGN KEY (nivel_riesgo_detectado) REFERENCES nivel_riesgo(id_riesgo)
);

-- Tabla: Bitacora_emociones
CREATE TABLE bitacora_emociones (
    id_bitacora SERIAL PRIMARY KEY,
    id_analisis INTEGER NOT NULL,
    timestamp_frame TIMESTAMP NOT NULL,
    emocion_dominante VARCHAR(50),
    intensidad DECIMAL(5,2),
    confidence DECIMAL(5,2),
    CONSTRAINT fk_bitacora_analisis FOREIGN KEY (id_analisis) REFERENCES analisis_facial_ia(id_analisis) ON DELETE CASCADE
);

-- Tabla: Estado_general
CREATE TABLE estado_general (
    id_estado SERIAL PRIMARY KEY,
    nombre VARCHAR(50) NOT NULL UNIQUE,
    descripcion VARCHAR(255),
    color VARCHAR(7),
    aplica_reporte BOOLEAN DEFAULT TRUE,
    fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabla: Historial_estado_reporte
CREATE TABLE historial_estado_reporte (
    id_historial SERIAL PRIMARY KEY,
    id_reporte INTEGER NOT NULL,
    id_estado INTEGER NOT NULL,
    id_usuario INTEGER NOT NULL,
    observacion TEXT,
    fecha_cambio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_historial_reporte FOREIGN KEY (id_reporte) REFERENCES reporte_incidente_escolar(id_reporte) ON DELETE CASCADE,
    CONSTRAINT fk_historial_estado FOREIGN KEY (id_estado) REFERENCES estado_general(id_estado),
    CONSTRAINT fk_historial_usuario FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario)
);

-- Tabla: Alerta_riesgo
CREATE TABLE alerta_riesgo (
    id_alerta SERIAL PRIMARY KEY,
    id_reporte INTEGER,
    id_analisis INTEGER,
    id_usuario_destino INTEGER NOT NULL,
    nivel_riesgo INTEGER NOT NULL,
    mensaje_alerta TEXT NOT NULL,
    prioridad INTEGER DEFAULT 1 CHECK (prioridad BETWEEN 1 AND 5),
    leida BOOLEAN DEFAULT FALSE,
    fecha_alerta TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_lectura TIMESTAMP,
    fecha_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_alerta_reporte FOREIGN KEY (id_reporte) REFERENCES reporte_incidente_escolar(id_reporte) ON DELETE CASCADE,
    CONSTRAINT fk_alerta_analisis FOREIGN KEY (id_analisis) REFERENCES analisis_facial_ia(id_analisis) ON DELETE CASCADE,
    CONSTRAINT fk_alerta_usuario FOREIGN KEY (id_usuario_destino) REFERENCES usuario(id_usuario),
    CONSTRAINT chk_origen CHECK ((id_reporte IS NOT NULL) OR (id_analisis IS NOT NULL))
);

-- Tabla: Seguimiento_caso
CREATE TABLE seguimiento_caso (
    id_seguimiento SERIAL PRIMARY KEY,
    id_reporte INTEGER NOT NULL,
    id_usuario_responsable INTEGER NOT NULL,
    id_estado INTEGER,
    comentario TEXT,
    fecha_estado TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_seguimiento_reporte FOREIGN KEY (id_reporte) REFERENCES reporte_incidente_escolar(id_reporte) ON DELETE CASCADE,
    CONSTRAINT fk_seguimiento_usuario FOREIGN KEY (id_usuario_responsable) REFERENCES usuario(id_usuario),
    CONSTRAINT fk_seguimiento_estado FOREIGN KEY (id_estado) REFERENCES estado_general(id_estado)
);

-- Tabla: Session_context (para logs desde Django)
CREATE TABLE session_context (
    id_session SERIAL PRIMARY KEY,
    session_id VARCHAR(100) UNIQUE,
    id_usuario INTEGER,
    ip_origen INET,
    user_agent TEXT,
    fecha_inicio TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fecha_actividad TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_session_usuario FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario)
);

-- Tabla: Chatbot_conversacion
CREATE TABLE chatbot_conversacion (
    id_conversacion SERIAL PRIMARY KEY,
    session_id UUID DEFAULT uuid_generate_v4(),
    nombres_estudiante VARCHAR(200),
    id_usuario INTEGER,
    inicio_conversacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    fin_conversacion TIMESTAMP,
    canal VARCHAR(50) DEFAULT 'web',
    CONSTRAINT fk_chatbot_usuario FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario)
);

-- Tabla: Chatbot_mensaje
CREATE TABLE chatbot_mensaje (
    id_mensaje SERIAL PRIMARY KEY,
    id_conversacion INTEGER NOT NULL,
    emisor VARCHAR(20) CHECK (emisor IN ('usuario', 'bot', 'psicologo')),
    mensaje TEXT NOT NULL,
    embedding_mensaje VECTOR(384),
    intencion_detectada VARCHAR(100),
    entidades_extraidas JSONB,
    analisis_sentimiento JSONB,
    requiere_atencion_humana BOOLEAN DEFAULT FALSE,
    timestamp_mensaje TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_mensaje_conversacion FOREIGN KEY (id_conversacion) REFERENCES chatbot_conversacion(id_conversacion) ON DELETE CASCADE
);

-- Tabla: Log_acciones
CREATE TABLE log_acciones (
    id_log SERIAL PRIMARY KEY,
    id_usuario INTEGER,
    accion VARCHAR(100) NOT NULL,
    tabla_afectada VARCHAR(100),
    registro_id INTEGER,
    datos_anteriores JSONB,
    datos_nuevos JSONB,
    ip_origen INET,
    user_agent TEXT,
    fecha_accion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_log_usuario FOREIGN KEY (id_usuario) REFERENCES usuario(id_usuario)
);

-- =====================================================
-- 3. INDICES OPTIMIZADOS
-- =====================================================

-- Índices para reportes
CREATE INDEX idx_reporte_fecha ON reporte_incidente_escolar(fecha_reporte DESC);
CREATE INDEX idx_reporte_curso ON reporte_incidente_escolar(id_curso);
CREATE INDEX idx_reporte_tipo ON reporte_incidente_escolar(id_tipo_incidente);
CREATE INDEX idx_reporte_riesgo ON reporte_incidente_escolar(nivel_riesgo_fk);
CREATE INDEX idx_reporte_estudiante ON reporte_incidente_escolar(nombres_estudiante);

-- Índices para alertas
CREATE INDEX idx_alerta_usuario_leida ON alerta_riesgo(id_usuario_destino, leida);
CREATE INDEX idx_alerta_fecha ON alerta_riesgo(fecha_alerta DESC);
CREATE INDEX idx_alerta_prioridad ON alerta_riesgo(prioridad, leida);

-- Índices para análisis facial
CREATE INDEX idx_analisis_fecha ON analisis_facial_ia(fecha_analisis DESC);
CREATE INDEX idx_analisis_curso ON analisis_facial_ia(id_curso);
CREATE INDEX idx_analisis_riesgo ON analisis_facial_ia(nivel_riesgo_detectado);

-- Índices de búsqueda de texto
CREATE INDEX idx_detalle_descripcion_fts ON detalle_incidente_escolar USING GIN(to_tsvector('spanish', descripcion_detalle));
CREATE INDEX idx_reporte_descripcion_fts ON reporte_incidente_escolar USING GIN(to_tsvector('spanish', COALESCE(descripcion_previa, '')));

-- Índices para JSONB
CREATE INDEX idx_analisis_emociones ON analisis_facial_ia USING GIN(emociones);
CREATE INDEX idx_chatbot_entidades ON chatbot_mensaje USING GIN(entidades_extraidas);

-- Índices para seguimiento
CREATE INDEX idx_seguimiento_reporte ON seguimiento_caso(id_reporte);
CREATE INDEX idx_seguimiento_estado ON seguimiento_caso(id_estado);
CREATE INDEX idx_detalle_reporte ON detalle_incidente_escolar(id_reporte);

-- Índices para logs
CREATE INDEX idx_log_fecha ON log_acciones(fecha_accion DESC);
CREATE INDEX idx_log_tabla ON log_acciones(tabla_afectada, registro_id);
CREATE INDEX idx_log_usuario ON log_acciones(id_usuario);
CREATE INDEX idx_log_accion ON log_acciones(accion);

-- Índices para sesiones
CREATE INDEX idx_session_id ON session_context(session_id);
CREATE INDEX idx_session_usuario ON session_context(id_usuario);

-- Índices vectoriales para pgvector
CREATE INDEX idx_reporte_embedding ON reporte_incidente_escolar 
USING ivfflat (embedding_descripcion vector_cosine_ops)
WHERE embedding_descripcion IS NOT NULL;

CREATE INDEX idx_chatbot_embedding ON chatbot_mensaje 
USING ivfflat (embedding_mensaje vector_cosine_ops)
WHERE embedding_mensaje IS NOT NULL;

-- =====================================================
-- 4. FUNCIONES DE LOG Y TRIGGERS
-- =====================================================

-- Funcion para actualizar fecha_modificacion
CREATE OR REPLACE FUNCTION update_fecha_modificacion()
RETURNS TRIGGER AS $$
BEGIN
    NEW.fecha_modificacion = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Funcion generica para loggear cambios (VERSION CORREGIDA)
CREATE OR REPLACE FUNCTION log_cambio()
RETURNS TRIGGER AS $$
DECLARE
    v_id_usuario INTEGER := NULL;
    v_ip INET := NULL;
    v_user_agent TEXT := NULL;
    v_datos_anteriores JSONB := NULL;
    v_datos_nuevos JSONB := NULL;
    v_registro_id INTEGER := NULL;
    v_id_column TEXT := '';
BEGIN
    -- Intentar obtener usuario de la sesion
    BEGIN
        v_id_usuario := current_setting('myapp.current_user_id', TRUE)::INTEGER;
    EXCEPTION WHEN OTHERS THEN
        v_id_usuario := NULL;
    END;
    
    BEGIN
        v_ip := current_setting('myapp.current_ip', TRUE)::INET;
    EXCEPTION WHEN OTHERS THEN
        v_ip := NULL;
    END;
    
    BEGIN
        v_user_agent := current_setting('myapp.current_user_agent', TRUE);
    EXCEPTION WHEN OTHERS THEN
        v_user_agent := NULL;
    END;
    
    -- Determinar la columna ID de la tabla
    SELECT column_name INTO v_id_column
    FROM information_schema.columns 
    WHERE table_schema = 'public'
      AND table_name = TG_TABLE_NAME 
      AND column_name LIKE 'id_%' 
      AND data_type = 'integer'
    LIMIT 1;
    
    IF TG_OP = 'UPDATE' THEN
        v_datos_anteriores := to_jsonb(OLD);
        v_datos_nuevos := to_jsonb(NEW);
        IF v_id_column IS NOT NULL THEN
            EXECUTE format('SELECT ($1).%I', v_id_column) INTO v_registro_id USING NEW;
        END IF;
    ELSIF TG_OP = 'DELETE' THEN
        v_datos_anteriores := to_jsonb(OLD);
        IF v_id_column IS NOT NULL THEN
            EXECUTE format('SELECT ($1).%I', v_id_column) INTO v_registro_id USING OLD;
        END IF;
    ELSIF TG_OP = 'INSERT' THEN
        v_datos_nuevos := to_jsonb(NEW);
        IF v_id_column IS NOT NULL THEN
            EXECUTE format('SELECT ($1).%I', v_id_column) INTO v_registro_id USING NEW;
        END IF;
    END IF;
    
    INSERT INTO log_acciones (
        id_usuario, accion, tabla_afectada, registro_id,
        datos_anteriores, datos_nuevos, ip_origen, user_agent
    ) VALUES (
        v_id_usuario, TG_OP, TG_TABLE_NAME, 
        v_registro_id,
        v_datos_anteriores, v_datos_nuevos, v_ip, v_user_agent
    );
    
    RETURN COALESCE(NEW, OLD);
END;
$$ LANGUAGE plpgsql;

-- =====================================================
-- 5. TRIGGERS DE LOG PARA CADA TABLA
-- =====================================================

-- Triggers para tabla rol
CREATE TRIGGER trigger_rol_modificacion
    BEFORE UPDATE ON rol
    FOR EACH ROW
    EXECUTE FUNCTION update_fecha_modificacion();

CREATE TRIGGER trigger_log_rol_insert AFTER INSERT ON rol FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_rol_update AFTER UPDATE ON rol FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_rol_delete AFTER DELETE ON rol FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- Triggers para tabla usuario
CREATE TRIGGER trigger_usuario_modificacion
    BEFORE UPDATE ON usuario
    FOR EACH ROW
    EXECUTE FUNCTION update_fecha_modificacion();

CREATE TRIGGER trigger_log_usuario_insert AFTER INSERT ON usuario FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_usuario_update AFTER UPDATE ON usuario FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_usuario_delete AFTER DELETE ON usuario FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- Triggers para tabla nivel
CREATE TRIGGER trigger_nivel_modificacion
    BEFORE UPDATE ON nivel
    FOR EACH ROW
    EXECUTE FUNCTION update_fecha_modificacion();

CREATE TRIGGER trigger_log_nivel_insert AFTER INSERT ON nivel FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_nivel_update AFTER UPDATE ON nivel FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_nivel_delete AFTER DELETE ON nivel FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- Triggers para tabla curso
CREATE TRIGGER trigger_curso_modificacion
    BEFORE UPDATE ON curso
    FOR EACH ROW
    EXECUTE FUNCTION update_fecha_modificacion();

CREATE TRIGGER trigger_log_curso_insert AFTER INSERT ON curso FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_curso_update AFTER UPDATE ON curso FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_curso_delete AFTER DELETE ON curso FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- Triggers para tabla tipo_incidente
CREATE TRIGGER trigger_tipo_incidente_modificacion
    BEFORE UPDATE ON tipo_incidente
    FOR EACH ROW
    EXECUTE FUNCTION update_fecha_modificacion();

CREATE TRIGGER trigger_log_tipo_incidente_insert AFTER INSERT ON tipo_incidente FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_tipo_incidente_update AFTER UPDATE ON tipo_incidente FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_tipo_incidente_delete AFTER DELETE ON tipo_incidente FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- Triggers para tabla frecuencia
CREATE TRIGGER trigger_frecuencia_modificacion
    BEFORE UPDATE ON frecuencia
    FOR EACH ROW
    EXECUTE FUNCTION update_fecha_modificacion();

CREATE TRIGGER trigger_log_frecuencia_insert AFTER INSERT ON frecuencia FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_frecuencia_update AFTER UPDATE ON frecuencia FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_frecuencia_delete AFTER DELETE ON frecuencia FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- Triggers para tabla reporte_incidente_escolar
CREATE TRIGGER trigger_reporte_modificacion
    BEFORE UPDATE ON reporte_incidente_escolar
    FOR EACH ROW
    EXECUTE FUNCTION update_fecha_modificacion();

CREATE TRIGGER trigger_log_reporte_insert AFTER INSERT ON reporte_incidente_escolar FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_reporte_update AFTER UPDATE ON reporte_incidente_escolar FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_reporte_delete AFTER DELETE ON reporte_incidente_escolar FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- Triggers para tabla detalle_incidente_escolar
CREATE TRIGGER trigger_detalle_modificacion
    BEFORE UPDATE ON detalle_incidente_escolar
    FOR EACH ROW
    EXECUTE FUNCTION update_fecha_modificacion();

CREATE TRIGGER trigger_log_detalle_insert AFTER INSERT ON detalle_incidente_escolar FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_detalle_update AFTER UPDATE ON detalle_incidente_escolar FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_detalle_delete AFTER DELETE ON detalle_incidente_escolar FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- Triggers para tabla analisis_facial_ia
CREATE TRIGGER trigger_analisis_modificacion
    BEFORE UPDATE ON analisis_facial_ia
    FOR EACH ROW
    EXECUTE FUNCTION update_fecha_modificacion();

CREATE TRIGGER trigger_log_analisis_insert AFTER INSERT ON analisis_facial_ia FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_analisis_update AFTER UPDATE ON analisis_facial_ia FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_analisis_delete AFTER DELETE ON analisis_facial_ia FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- Triggers para tabla estado_general
CREATE TRIGGER trigger_log_estado_insert AFTER INSERT ON estado_general FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_estado_update AFTER UPDATE ON estado_general FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_estado_delete AFTER DELETE ON estado_general FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- Triggers para tabla historial_estado_reporte
CREATE TRIGGER trigger_log_historial_insert AFTER INSERT ON historial_estado_reporte FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_historial_update AFTER UPDATE ON historial_estado_reporte FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_historial_delete AFTER DELETE ON historial_estado_reporte FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- Triggers para tabla alerta_riesgo
CREATE TRIGGER trigger_alerta_modificacion
    BEFORE UPDATE ON alerta_riesgo
    FOR EACH ROW
    EXECUTE FUNCTION update_fecha_modificacion();

CREATE TRIGGER trigger_log_alerta_insert AFTER INSERT ON alerta_riesgo FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_alerta_update AFTER UPDATE ON alerta_riesgo FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_alerta_delete AFTER DELETE ON alerta_riesgo FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- Triggers para tabla seguimiento_caso
CREATE TRIGGER trigger_log_seguimiento_insert AFTER INSERT ON seguimiento_caso FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_seguimiento_update AFTER UPDATE ON seguimiento_caso FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_seguimiento_delete AFTER DELETE ON seguimiento_caso FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- Triggers para tabla session_context
CREATE TRIGGER trigger_log_session_insert AFTER INSERT ON session_context FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_session_update AFTER UPDATE ON session_context FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_session_delete AFTER DELETE ON session_context FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- Triggers para tabla chatbot_conversacion
CREATE TRIGGER trigger_log_chatbot_insert AFTER INSERT ON chatbot_conversacion FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_chatbot_update AFTER UPDATE ON chatbot_conversacion FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_chatbot_delete AFTER DELETE ON chatbot_conversacion FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- Triggers para tabla chatbot_mensaje
CREATE TRIGGER trigger_log_mensaje_insert AFTER INSERT ON chatbot_mensaje FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_mensaje_update AFTER UPDATE ON chatbot_mensaje FOR EACH ROW EXECUTE FUNCTION log_cambio();
CREATE TRIGGER trigger_log_mensaje_delete AFTER DELETE ON chatbot_mensaje FOR EACH ROW EXECUTE FUNCTION log_cambio();

-- =====================================================
-- 6. TRIGGERS DE NEGOCIO
-- =====================================================

-- Funcion para calcular nivel de riesgo del reporte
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

CREATE TRIGGER trigger_calcular_riesgo_reporte
    BEFORE INSERT ON reporte_incidente_escolar
    FOR EACH ROW
    EXECUTE FUNCTION calcular_nivel_riesgo_reporte();

-- Funcion para validar detalle del reporte
CREATE OR REPLACE FUNCTION validar_detalle_reporte()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.confirmacion_veracidad = FALSE THEN
        RAISE EXCEPTION 'Debe aceptar el compromiso de veracidad';
    END IF;
    
    IF LENGTH(TRIM(NEW.descripcion_detalle)) < 20 THEN
        RAISE EXCEPTION 'La descripcion debe tener al menos 20 caracteres';
    END IF;
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_validar_detalle_reporte
    BEFORE INSERT ON detalle_incidente_escolar
    FOR EACH ROW
    EXECUTE FUNCTION validar_detalle_reporte();

-- Funcion para analizar sentimiento en chatbot
CREATE OR REPLACE FUNCTION analizar_sentimiento_chatbot()
RETURNS TRIGGER AS $$
BEGIN
    IF NEW.mensaje ~* '(ayuda|emergencia|suicidio|matar|morir|depresion|ansiedad|violencia|abuso|golpe|acoso)' THEN
        NEW.requiere_atencion_humana := TRUE;
        NEW.intencion_detectada := 'EMERGENCIA';
        
        INSERT INTO alerta_riesgo (id_usuario_destino, nivel_riesgo, mensaje_alerta, prioridad)
        SELECT 
            id_usuario,
            (SELECT id_riesgo FROM nivel_riesgo WHERE nro_riesgo = 4),
            'Emergencia detectada en chatbot: ' || LEFT(NEW.mensaje, 150),
            5
        FROM usuario
        WHERE id_rol = 3
        LIMIT 1;
    ELSE
        NEW.intencion_detectada := 'CONSULTA_NORMAL';
    END IF;
    
    NEW.analisis_sentimiento := jsonb_build_object(
        'tiene_palabras_emergencia', NEW.requiere_atencion_humana,
        'longitud_mensaje', LENGTH(NEW.mensaje)
    );
    
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trigger_analisis_chatbot
    BEFORE INSERT ON chatbot_mensaje
    FOR EACH ROW
    EXECUTE FUNCTION analizar_sentimiento_chatbot();

-- =====================================================
-- 7. DATOS INICIALES
-- =====================================================

INSERT INTO rol (nombre_rol, descripcion) VALUES
('Administrador', 'Acceso total al sistema'),
('Director', 'Gestion de reportes y seguimiento'),
('Psicologo', 'Intervencion psicologica y seguimiento');

INSERT INTO nivel (nombre_nivel, descripcion) VALUES
('Primaria', 'Educacion Primaria - Grados 1ro a 6to'),
('Secundaria', 'Educacion Secundaria - Grados 1ro a 6to');

INSERT INTO curso (id_nivel, nro_grado, paralelo) VALUES
(1, 1, 'A'), (1, 1, 'B'),
(1, 2, 'A'), (1, 2, 'B'),
(1, 3, 'A'), (1, 3, 'B'),
(1, 4, 'A'), (1, 4, 'B'),
(1, 5, 'A'), (1, 5, 'B'),
(1, 6, 'A'), (1, 6, 'B'),
(2, 1, 'A'), (2, 1, 'B'),
(2, 2, 'A'), (2, 2, 'B'),
(2, 3, 'A'), (2, 3, 'B'),
(2, 4, 'A'), (2, 4, 'B'),
(2, 5, 'A'), (2, 5, 'B'),
(2, 6, 'A'), (2, 6, 'B');

INSERT INTO tipo_incidente (nombre, descripcion, nivel_riesgo_base, categoria) VALUES
('Acoso verbal o burlas', 'Insultos, apodos, burlas repetitivas', 30, 'VIOLENCIA'),
('Acoso fisico o violencia', 'Golpes, empujones, violencia fisica', 75, 'VIOLENCIA'),
('Exclusion o aislamiento', 'Dejar fuera al companero intencionalmente', 40, 'SOCIAL'),
('Ciberacoso', 'Acoso a traves de redes sociales o internet', 55, 'VIOLENCIA'),
('Malestar emocional', 'Tristeza, ansiedad, depresion', 35, 'EMOCIONAL'),
('Discriminacion', 'Trato desigual por raza, genero, religion, etc.', 60, 'SOCIAL'),
('Conflicto entre companeros', 'Peleas o desacuerdos sin violencia fisica', 25, 'SOCIAL'),
('Ideacion suicida', 'Pensamientos o comentarios sobre suicidio', 95, 'EMOCIONAL'),
('Autolesion', 'Cortes o dano autoinfligido', 90, 'EMOCIONAL'),
('Violencia sexual', 'Acoso o abuso sexual', 100, 'VIOLENCIA'),
('Amenaza', 'Amenazas de dano fisico o psicologico', 80, 'VIOLENCIA'),
('Consumo de sustancias', 'Drogas, alcohol en el colegio', 70, 'SALUD'),
('Bullying', 'Cualquier forma de acoso escolar', 50, 'VIOLENCIA'),
('Otro', 'Incidentes no categorizados previamente', 20, 'OTRO');

INSERT INTO frecuencia (nombre_frecuencia, descripcion, ponderacion) VALUES
('Primera vez', 'Ocurrio por primera vez', 5),
('Segunda vez o mas', 'Es una situacion recurrente', 25);

INSERT INTO nivel_riesgo (nombre_riesgo, color_riesgo, nro_riesgo, requiere_accion_inmediata, puntaje_minimo, puntaje_maximo) VALUES
('Bajo', '#2ECC71', 1, FALSE, 0, 20),
('Moderado', '#F1C40F', 2, FALSE, 21, 40),
('Medio-Alto', '#F39C12', 3, FALSE, 41, 60),
('Alto', '#E67E22', 4, TRUE, 61, 80),
('Critico', '#E74C3C', 5, TRUE, 81, 100);

INSERT INTO estado_general (nombre, descripcion, color) VALUES
('Pendiente', 'Esperando revision', '#F39C12'),
('En revision', 'Siendo analizado', '#3498DB'),
('En seguimiento', 'Caso activo', '#9B59B6'),
('Resuelto', 'Caso cerrado', '#2ECC71'),
('Anulado', 'Reporte anulado o eliminado', '#95A5A6');

INSERT INTO usuario (id_rol, nombres, ap_paterno, ap_materno, correo, clave_hash, telefono) VALUES
(1, 'Administrador', '', '', 'admin@email.com', '$2b$12$0rlIywL2aLMqh5jnkEBA0OuL4VcCxKMWLu1Id9VjmqNBsOccveday', '70000000'),
(2, 'Director', '', '', 'director@email.com', '$2b$12$0rlIywL2aLMqh5jnkEBA0OuL4VcCxKMWLu1Id9VjmqNBsOccveday', '70000001'),
(3, 'Psicologo', '', '', 'psicologo@email.com', '$2b$12$0rlIywL2aLMqh5jnkEBA0OuL4VcCxKMWLu1Id9VjmqNBsOccveday', '70000002');

-- =====================================================
-- 8. VISTAS OPTIMIZADAS
-- =====================================================

-- Vista dashboard directivo
CREATE OR REPLACE VIEW vista_dashboard_directivo AS
SELECT 
    COALESCE((SELECT COUNT(*) FROM reporte_incidente_escolar WHERE fecha_reporte >= CURRENT_DATE - INTERVAL '30 days'), 0) as reportes_30dias,
    COALESCE((SELECT COUNT(*) FROM alerta_riesgo WHERE leida = FALSE), 0) as alertas_no_leidas,
    COALESCE((SELECT COUNT(*) FROM alerta_riesgo WHERE prioridad >= 4 AND leida = FALSE), 0) as alertas_criticas,
    COALESCE((SELECT COUNT(*) FROM analisis_facial_ia WHERE fecha_analisis >= CURRENT_DATE - INTERVAL '30 days'), 0) as analisis_30dias,
    COALESCE((SELECT COUNT(*) FROM reporte_incidente_escolar WHERE fecha_reporte >= CURRENT_DATE), 0) as reportes_hoy,
    COALESCE((SELECT COUNT(*) FROM chatbot_conversacion WHERE inicio_conversacion >= CURRENT_DATE), 0) as conversaciones_hoy;

-- Vista reportes por nivel de riesgo
CREATE OR REPLACE VIEW vista_reportes_riesgo AS
SELECT 
    nr.nombre_riesgo,
    nr.color_riesgo,
    nr.nro_riesgo,
    COUNT(r.id_reporte) as total_reportes
FROM nivel_riesgo nr
LEFT JOIN reporte_incidente_escolar r ON r.nivel_riesgo_fk = nr.id_riesgo
GROUP BY nr.id_riesgo, nr.nombre_riesgo, nr.color_riesgo, nr.nro_riesgo
ORDER BY nr.nro_riesgo;

-- Vista ultimos reportes
CREATE OR REPLACE VIEW vista_ultimos_reportes AS
SELECT 
    r.id_reporte,
    r.nombres_estudiante,
    c.nombre_completo as curso,
    ti.nombre as tipo_incidente,
    nr.nombre_riesgo as nivel_riesgo,
    nr.color_riesgo,
    r.fecha_reporte,
    CASE WHEN d.id_detalle IS NOT NULL THEN 'Completado' ELSE 'Pendiente' END as estado_detalle
FROM reporte_incidente_escolar r
JOIN curso c ON r.id_curso = c.id_curso
JOIN tipo_incidente ti ON r.id_tipo_incidente = ti.id_tipo_incidente
LEFT JOIN nivel_riesgo nr ON r.nivel_riesgo_fk = nr.id_riesgo
LEFT JOIN detalle_incidente_escolar d ON r.id_reporte = d.id_reporte
ORDER BY r.fecha_reporte DESC
LIMIT 50;

-- Vista estadisticas incidentes
CREATE OR REPLACE VIEW vista_estadisticas_incidentes AS
SELECT 
    ti.nombre as tipo_incidente,
    ti.categoria,
    COUNT(r.id_reporte) as cantidad,
    AVG(COALESCE(nr.nro_riesgo, 0)) as nivel_promedio
FROM tipo_incidente ti
LEFT JOIN reporte_incidente_escolar r ON ti.id_tipo_incidente = r.id_tipo_incidente
LEFT JOIN nivel_riesgo nr ON r.nivel_riesgo_fk = nr.id_riesgo
GROUP BY ti.id_tipo_incidente, ti.nombre, ti.categoria
ORDER BY cantidad DESC;

-- Vista ultimos logs
CREATE OR REPLACE VIEW vista_ultimos_logs AS
SELECT 
    l.id_log,
    u.nombres as usuario,
    u.correo,
    l.accion,
    l.tabla_afectada,
    l.registro_id,
    l.ip_origen,
    l.fecha_accion
FROM log_acciones l
LEFT JOIN usuario u ON l.id_usuario = u.id_usuario
ORDER BY l.fecha_accion DESC
LIMIT 100;

-- =====================================================
-- 9. FUNCIONES PARA LOG DESDE DJANGO
-- =====================================================

CREATE OR REPLACE FUNCTION set_current_user(user_id INTEGER)
RETURNS VOID AS $$
BEGIN
    PERFORM set_config('myapp.current_user_id', user_id::TEXT, FALSE);
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION set_current_ip(ip_address INET)
RETURNS VOID AS $$
BEGIN
    PERFORM set_config('myapp.current_ip', ip_address::TEXT, FALSE);
END;
$$ LANGUAGE plpgsql;

CREATE OR REPLACE FUNCTION set_current_user_agent(ua TEXT)
RETURNS VOID AS $$
BEGIN
    PERFORM set_config('myapp.current_user_agent', ua, FALSE);
END;
$$ LANGUAGE plpgsql;

-- =====================================================
-- 10. VERIFICACION FINAL
-- =====================================================

DO $$
DECLARE
    tabla_count INTEGER;
    vista_count INTEGER;
    funcion_count INTEGER;
    trigger_count INTEGER;
BEGIN
    SELECT COUNT(*) INTO tabla_count FROM information_schema.tables 
    WHERE table_schema = 'public' AND table_type = 'BASE TABLE';
    
    SELECT COUNT(*) INTO vista_count FROM information_schema.views 
    WHERE table_schema = 'public';
    
    SELECT COUNT(*) INTO funcion_count FROM pg_proc 
    WHERE pronamespace = 'public'::regnamespace AND proname NOT LIKE 'pg_%';
    
    SELECT COUNT(*) INTO trigger_count FROM pg_trigger 
    WHERE tgname NOT LIKE 'pg_%';
    
    RAISE NOTICE '';
    RAISE NOTICE '============================================================';
    RAISE NOTICE 'BASE DE DATOS COMPLETADA - VERSION FINAL';
    RAISE NOTICE '============================================================';
    RAISE NOTICE 'Tablas creadas: %', tabla_count;
    RAISE NOTICE 'Vistas creadas: %', vista_count;
    RAISE NOTICE 'Funciones: %', funcion_count;
    RAISE NOTICE 'Triggers totales: %', trigger_count;
    RAISE NOTICE '';
    RAISE NOTICE 'TRIGGERS DE LOG IMPLEMENTADOS:';
    RAISE NOTICE '  - rol (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '  - usuario (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '  - nivel (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '  - curso (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '  - tipo_incidente (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '  - frecuencia (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '  - reporte_incidente_escolar (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '  - detalle_incidente_escolar (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '  - analisis_facial_ia (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '  - estado_general (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '  - historial_estado_reporte (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '  - alerta_riesgo (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '  - seguimiento_caso (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '  - session_context (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '  - chatbot_conversacion (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '  - chatbot_mensaje (INSERT, UPDATE, DELETE)';
    RAISE NOTICE '';
    RAISE NOTICE 'TRIGGERS DE NEGOCIO:';
    RAISE NOTICE '  - calcular_nivel_riesgo_reporte (BEFORE INSERT)';
    RAISE NOTICE '  - validar_detalle_reporte (BEFORE INSERT)';
    RAISE NOTICE '  - analizar_sentimiento_chatbot (BEFORE INSERT)';
    RAISE NOTICE '';
    RAISE NOTICE 'CREDENCIALES DE ACCESO:';
    RAISE NOTICE '  Admin: admin@email.com / 123456';
    RAISE NOTICE '  Director: director@email.com / 123456';
    RAISE NOTICE '  Psicologo: psicologo@email.com / 123456';
    RAISE NOTICE '';
    RAISE NOTICE 'FUNCIONES PARA LOG DESDE DJANGO:';
    RAISE NOTICE '  SELECT set_current_user(1);';
    RAISE NOTICE '  SELECT set_current_ip(''192.168.1.1''::INET);';
    RAISE NOTICE '  SELECT set_current_user_agent(''Mozilla/5.0...'');';
    RAISE NOTICE '============================================================';
END;
$$;

-- 1. Eliminar trigger actual
DROP TRIGGER IF EXISTS trigger_calcular_riesgo_reporte ON reporte_incidente_escolar;

-- 2. Función solo cálculo (BEFORE INSERT)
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

-- 3. Trigger BEFORE INSERT (solo cálculo)
CREATE TRIGGER trigger_calcular_riesgo_reporte
BEFORE INSERT ON reporte_incidente_escolar
FOR EACH ROW
EXECUTE FUNCTION calcular_nivel_riesgo_reporte();

-- 4. Función para crear alerta (AFTER INSERT)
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

-- 5. Trigger AFTER INSERT (crea alerta)
CREATE TRIGGER trigger_crear_alerta_riesgo
AFTER INSERT ON reporte_incidente_escolar
FOR EACH ROW
EXECUTE FUNCTION crear_alerta_riesgo();