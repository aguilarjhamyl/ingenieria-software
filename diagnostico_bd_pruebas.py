from django.db import connections

db = connections["diagnostico_pruebas"] if "diagnostico_pruebas" in connections else None

if db is None:
    config = connections["default"].settings_dict.copy()
    config["NAME"] = "test_sis_psicoemocional"
    config["TEST"] = {}
    config["CONN_MAX_AGE"] = 0
    connections.databases["diagnostico_pruebas"] = config
    db = connections["diagnostico_pruebas"]

try:
    with db.cursor() as cursor:
        print("\n=== FUNCIONES DE RIESGO ===")
        cursor.execute("""
            SELECT proname
            FROM pg_proc
            JOIN pg_namespace ON pg_namespace.oid = pg_proc.pronamespace
            WHERE nspname = 'public'
              AND proname IN (
                  'calcular_nivel_riesgo_reporte',
                  'crear_alerta_riesgo'
              )
            ORDER BY proname
        """)
        funciones = [fila[0] for fila in cursor.fetchall()]
        print(funciones)

        print("\n=== TRIGGERS DEL REPORTE ===")
        cursor.execute("""
            SELECT tgname
            FROM pg_trigger
            WHERE tgrelid = 'reporte_incidente_escolar'::regclass
              AND NOT tgisinternal
            ORDER BY tgname
        """)
        print([fila[0] for fila in cursor.fetchall()])
finally:
    if db is not None:
        db.close()
