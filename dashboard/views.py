from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.db import connection
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from datetime import datetime, timedelta

@login_required
def dashboard(request):
    with connection.cursor() as cursor:
        # --- Tarjetas resumen ---
        # Total casos activos (seguimiento_caso con estado "En seguimiento" o "Pendiente")
        cursor.execute("""
            SELECT COUNT(DISTINCT r.id_reporte)
            FROM reporte_incidente_escolar r
            JOIN seguimiento_caso sc ON r.id_reporte = sc.id_reporte
            JOIN estado_general eg ON sc.id_estado = eg.id_estado
            WHERE eg.nombre IN ('Pendiente', 'En seguimiento')
        """)
        total_casos_activos = cursor.fetchone()[0] or 0

        # Total riesgo alto/crítico (nro_riesgo >= 4)
        cursor.execute("""
            SELECT COUNT(*) FROM reporte_incidente_escolar r
            JOIN nivel_riesgo nr ON r.nivel_riesgo_fk = nr.id_riesgo
            WHERE nr.nro_riesgo >= 4
        """)
        total_alto_critico = cursor.fetchone()[0] or 0

        # Alertas generadas (total de filas en alerta_riesgo)
        cursor.execute("SELECT COUNT(*) FROM alerta_riesgo")
        total_alertas_generadas = cursor.fetchone()[0] or 0

        # Intervenciones exitosas (estado "Resuelto" en seguimiento)
        cursor.execute("""
            SELECT COUNT(DISTINCT r.id_reporte)
            FROM reporte_incidente_escolar r
            JOIN seguimiento_caso sc ON r.id_reporte = sc.id_reporte
            JOIN estado_general eg ON sc.id_estado = eg.id_estado
            WHERE eg.nombre = 'Resuelto'
        """)
        intervenciones_exitosas = cursor.fetchone()[0] or 0

        # --- Datos para gráficos ---
        # Incidentes por tipo (top 6)
        cursor.execute("""
            SELECT ti.nombre, COUNT(r.id_reporte) as total
            FROM tipo_incidente ti
            LEFT JOIN reporte_incidente_escolar r ON ti.id_tipo_incidente = r.id_tipo_incidente
            WHERE ti.activo = TRUE
            GROUP BY ti.id_tipo_incidente, ti.nombre
            ORDER BY total DESC
            LIMIT 6
        """)
        incidentes_labels = []
        incidentes_data = []
        for row in cursor.fetchall():
            incidentes_labels.append(row[0])
            incidentes_data.append(row[1])

        # Evolución semanal de riesgo alto/crítico
        cursor.execute("""
            SELECT DATE_TRUNC('week', r.fecha_reporte) as semana,
                   SUM(CASE WHEN nr.nro_riesgo >= 4 THEN 1 ELSE 0 END) as alto_critico,
                   COUNT(*) as total
            FROM reporte_incidente_escolar r
            JOIN nivel_riesgo nr ON r.nivel_riesgo_fk = nr.id_riesgo
            WHERE r.fecha_reporte >= CURRENT_DATE - INTERVAL '6 weeks'
            GROUP BY semana
            ORDER BY semana
        """)
        evolucion_labels = []
        evolucion_alto = []
        evolucion_total = []
        for row in cursor.fetchall():
            evolucion_labels.append(row[0].strftime('%d/%m') if row[0] else '')
            evolucion_alto.append(row[1])
            evolucion_total.append(row[2])

        # --- Últimos reportes (para tabla del dashboard) ---
        cursor.execute("""
            SELECT r.id_reporte, r.nombres_estudiante, c.nombre_completo,
                   ti.nombre, nr.nombre_riesgo, r.fecha_reporte,
                   eg.nombre as estado
            FROM reporte_incidente_escolar r
            JOIN curso c ON r.id_curso = c.id_curso
            JOIN tipo_incidente ti ON r.id_tipo_incidente = ti.id_tipo_incidente
            LEFT JOIN nivel_riesgo nr ON r.nivel_riesgo_fk = nr.id_riesgo
            LEFT JOIN seguimiento_caso sc ON r.id_reporte = sc.id_reporte
            LEFT JOIN estado_general eg ON sc.id_estado = eg.id_estado
            ORDER BY r.fecha_reporte DESC
            LIMIT 10
        """)
        ultimos_reportes = []
        for row in cursor.fetchall():
            riesgo_texto = row[4] or 'No asignado'
            # Mapeo a clases CSS: bajo, moderado, alto, critico
            riesgo_clase = {
                'Bajo': 'bajo',
                'Moderado': 'moderado',
                'Medio-Alto': 'alto',
                'Alto': 'alto',
                'Critico': 'critico'
            }.get(riesgo_texto, 'bajo')
            ultimos_reportes.append({
                'id': row[0],
                'estudiante': row[1],
                'curso': row[2],
                'tipo': row[3],
                'riesgo_texto': riesgo_texto,
                'riesgo_clase': riesgo_clase,
                'fecha': row[5].strftime('%d/%m/%Y') if row[5] else '',
                'estado': row[6] or 'Pendiente'
            })

        # --- Datos para la sección "Gestión de Casos" ---
        cursor.execute("""
            SELECT r.id_reporte, r.nombres_estudiante, c.nombre_completo,
                   ti.nombre as incidente, nr.nombre_riesgo,
                   COUNT(ar.id_alerta) as alertas,
                   COALESCE(eg.nombre, 'Pendiente') as estado,
                   r.descripcion_previa
            FROM reporte_incidente_escolar r
            JOIN curso c ON r.id_curso = c.id_curso
            JOIN tipo_incidente ti ON r.id_tipo_incidente = ti.id_tipo_incidente
            LEFT JOIN nivel_riesgo nr ON r.nivel_riesgo_fk = nr.id_riesgo
            LEFT JOIN alerta_riesgo ar ON r.id_reporte = ar.id_reporte
            LEFT JOIN seguimiento_caso sc ON r.id_reporte = sc.id_reporte
            LEFT JOIN estado_general eg ON sc.id_estado = eg.id_estado
            GROUP BY r.id_reporte, r.nombres_estudiante, c.nombre_completo,
                     ti.nombre, nr.nombre_riesgo, eg.nombre, r.descripcion_previa
            ORDER BY r.fecha_reporte DESC
        """)
        casos_list = []
        for row in cursor.fetchall():
            riesgo = row[4] or 'Bajo'
            casos_list.append({
                'id': row[0],
                'estudiante': row[1],
                'curso': row[2],
                'incidente': row[3],
                'riesgo': riesgo,
                'alertas': row[5],
                'estado': row[6],
                'descripcion': row[7] or 'Sin descripción'
            })

        # --- Datos para sección "Alertas Activas" ---
        cursor.execute("""
            SELECT ar.id_alerta, r.id_reporte, r.nombres_estudiante, c.nombre_completo,
                   ti.nombre as incidente, nr.nombre_riesgo,
                   ar.mensaje_alerta, ar.fecha_alerta, ar.leida
            FROM alerta_riesgo ar
            JOIN reporte_incidente_escolar r ON ar.id_reporte = r.id_reporte
            JOIN curso c ON r.id_curso = c.id_curso
            JOIN tipo_incidente ti ON r.id_tipo_incidente = ti.id_tipo_incidente
            JOIN nivel_riesgo nr ON r.nivel_riesgo_fk = nr.id_riesgo
            WHERE ar.leida = FALSE
            ORDER BY ar.fecha_alerta DESC
        """)
        alertas_list = []
        for row in cursor.fetchall():
            alertas_list.append({
                'id_alerta': row[0],
                'id_reporte': row[1],
                'estudiante': row[2],
                'curso': row[3],
                'incidente': row[4],
                'riesgo': row[5],
                'mensaje': row[6],
                'fecha': row[7].strftime('%d/%m/%Y %H:%M'),
                'alertas': 1  # cada alerta es individual, pero para el badge mostramos 1
            })

        # --- Datos para sección "Reportes IA" (gráficos adicionales) ---
        # Bullying por grado (podemos usar los datos de tipo_incidente filtrando por "bullying")
        cursor.execute("""
            SELECT c.nro_grado, COUNT(r.id_reporte)
            FROM reporte_incidente_escolar r
            JOIN curso c ON r.id_curso = c.id_curso
            JOIN tipo_incidente ti ON r.id_tipo_incidente = ti.id_tipo_incidente
            WHERE ti.nombre ILIKE '%bullying%' OR ti.nombre ILIKE '%acoso%'
            GROUP BY c.nro_grado
            ORDER BY c.nro_grado
        """)
        bullying_grados_labels = []
        bullying_grados_data = []
        for row in cursor.fetchall():
            bullying_grados_labels.append(f"{row[0]}°")
            bullying_grados_data.append(row[1])

        # Niveles de ansiedad (simulado o con análisis_facial_ia)
        cursor.execute("""
            SELECT 
                SUM(CASE WHEN nr.nro_riesgo = 1 THEN 1 ELSE 0 END) as bajo,
                SUM(CASE WHEN nr.nro_riesgo = 2 THEN 1 ELSE 0 END) as moderado,
                SUM(CASE WHEN nr.nro_riesgo = 3 THEN 1 ELSE 0 END) as alto,
                SUM(CASE WHEN nr.nro_riesgo >= 4 THEN 1 ELSE 0 END) as critico
            FROM reporte_incidente_escolar r
            JOIN nivel_riesgo nr ON r.nivel_riesgo_fk = nr.id_riesgo
            WHERE r.fecha_reporte >= CURRENT_DATE - INTERVAL '30 days'
        """)
        row = cursor.fetchone()
        ansiedad_niveles_data = [row[0] or 0, row[1] or 0, row[2] or 0, row[3] or 0]

        # Porcentaje de riesgo moderado
        total_reportes = sum(ansiedad_niveles_data)
        porcentaje_riesgo_moderado = round((ansiedad_niveles_data[1] / total_reportes * 100), 1) if total_reportes else 0
        grados_recomendados = "6to primaria y 2do secundaria"  # podrías calcularlo dinámicamente

        # --- Datos para Administrar Usuarios ---
        cursor.execute("""
            SELECT u.id_usuario, u.nombres, u.ap_paterno, u.ap_materno,
                   u.correo, r.nombre_rol, u.estado
            FROM usuario u
            JOIN rol r ON u.id_rol = r.id_rol
        """)
        usuarios_list = []
        for row in cursor.fetchall():
            usuarios_list.append({
                'id': row[0],
                'nombres': f"{row[1]} {row[2] or ''} {row[3] or ''}".strip(),
                'correo': row[4],
                'rol': row[5],
                'estado': row[6]
            })

        # ---- Distribución de reportes por nivel de riesgo (para gráfico circular/barra) ----
        cursor.execute("""
            SELECT nr.nombre_riesgo, nr.color_riesgo, COUNT(r.id_reporte) as total
            FROM nivel_riesgo nr
            LEFT JOIN reporte_incidente_escolar r ON r.nivel_riesgo_fk = nr.id_riesgo
            GROUP BY nr.id_riesgo, nr.nombre_riesgo, nr.color_riesgo
            ORDER BY nr.nro_riesgo
        """)
        riesgo_labels = []
        riesgo_data = []
        riesgo_colors = []
        for row in cursor.fetchall():
            riesgo_labels.append(row[0])
            riesgo_data.append(row[2])
            riesgo_colors.append(row[1])  # color HTML desde la tabla nivel_riesgo

        # ---- Emociones predominantes detectadas por IA (últimos 30 días) ----
        cursor.execute("""
            SELECT afecto_predominante, COUNT(*) as total
            FROM analisis_facial_ia
            WHERE fecha_analisis >= CURRENT_DATE - INTERVAL '30 days'
            AND afecto_predominante IS NOT NULL
            GROUP BY afecto_predominante
            ORDER BY total DESC
            LIMIT 5
        """)
        emociones_labels = []
        emociones_data = []
        for row in cursor.fetchall():
            emociones_labels.append(row[0])
            emociones_data.append(row[1])

        # ---- Incidentes por curso (top 10) ----
        cursor.execute("""
            SELECT c.nombre_completo, COUNT(r.id_reporte) as total
            FROM curso c
            LEFT JOIN reporte_incidente_escolar r ON r.id_curso = c.id_curso
            GROUP BY c.id_curso, c.nombre_completo
            ORDER BY total DESC
            LIMIT 10
        """)
        curso_labels = []
        curso_data = []
        for row in cursor.fetchall():
            curso_labels.append(row[0])
            curso_data.append(row[1])

        cursor.execute("SELECT COUNT(DISTINCT nombres_estudiante) FROM reporte_incidente_escolar")
        total_estudiantes = cursor.fetchone()[0] or 0

        cursor.execute("SELECT COUNT(*) FROM reporte_incidente_escolar")
        total_reportes = cursor.fetchone()[0] or 0

        cursor.execute("""
            SELECT COUNT(*) FROM reporte_incidente_escolar r
            JOIN nivel_riesgo nr ON r.nivel_riesgo_fk = nr.id_riesgo
            WHERE nr.nro_riesgo >= 4
        """)
        total_alto_critico = cursor.fetchone()[0] or 0

        # Total de alertas no leídas (o total de alertas)
        cursor.execute("SELECT COUNT(*) FROM alerta_riesgo WHERE leida = FALSE")
        total_alertas = cursor.fetchone()[0] or 0

    incidentes_zip = list(zip(incidentes_labels, incidentes_data))
    riesgo_zip = list(zip(riesgo_labels, riesgo_data, riesgo_colors))
    emociones_zip = list(zip(emociones_labels, emociones_data))
    curso_zip = list(zip(curso_labels, curso_data))

    context = {
        'total_casos_activos': total_casos_activos,
        'total_alto_critico': total_alto_critico,
        'total_alertas_generadas': total_alertas_generadas,
        'intervenciones_exitosas': intervenciones_exitosas,
        'incidentes_labels': incidentes_labels,
        'incidentes_data': incidentes_data,
        'evolucion_labels': evolucion_labels,
        'evolucion_alto': evolucion_alto,
        'evolucion_total': evolucion_total,
        'ultimos_reportes': ultimos_reportes,
        'casos_json': json.dumps(casos_list),
        'alertas_json': json.dumps(alertas_list),
        'usuarios_json': json.dumps(usuarios_list),
        'bullying_grados_labels': json.dumps(bullying_grados_labels),
        'bullying_grados_data': json.dumps(bullying_grados_data),
        'ansiedad_niveles_data': json.dumps(ansiedad_niveles_data),
        'porcentaje_riesgo_moderado': porcentaje_riesgo_moderado,
        'grados_recomendados': grados_recomendados,
        'riesgo_labels': riesgo_labels,
        'riesgo_data': riesgo_data,
        'riesgo_colors': riesgo_colors,
        'emociones_labels': emociones_labels,
        'emociones_data': emociones_data,
        'curso_labels': curso_labels,
        'curso_data': curso_data,
        'total_estudiantes': total_estudiantes,
        'total_reportes': total_reportes,
        'total_alertas': total_alertas_generadas,
        'evolucion_labels': evolucion_labels,
        'evolucion_alto': evolucion_alto,
        'evolucion_total': evolucion_total,
        'incidentes_labels': incidentes_labels,
        'incidentes_data': incidentes_data,
        'ultimos_reportes': ultimos_reportes,
        'incidentes_zip': list(zip(incidentes_labels, incidentes_data)),
        'riesgo_zip': list(zip(riesgo_labels, riesgo_data, riesgo_colors)),
        'emociones_zip': list(zip(emociones_labels, emociones_data)),
        'curso_zip': list(zip(curso_labels, curso_data)),
        'total_estudiantes': total_estudiantes,
        'total_reportes': total_reportes,
        'total_alto_critico': total_alto_critico,
        'total_alertas': total_alertas,
        'ultimos_reportes': ultimos_reportes,
    }
    return render(request, 'dashboard-tailwind.html', context)


@login_required
@csrf_exempt
def generar_alerta(request):
    """Endpoint para crear una alerta manual desde el modal."""
    if request.method == 'POST':
        data = json.loads(request.body)
        id_reporte = data.get('id_reporte')
        if not id_reporte:
            return JsonResponse({'success': False, 'error': 'ID de reporte requerido'})
        with connection.cursor() as cursor:
            # Obtener el nivel de riesgo del reporte
            cursor.execute("""
                SELECT nr.id_riesgo, nr.nro_riesgo, r.nombres_estudiante
                FROM reporte_incidente_escolar r
                JOIN nivel_riesgo nr ON r.nivel_riesgo_fk = nr.id_riesgo
                WHERE r.id_reporte = %s
            """, [id_reporte])
            row = cursor.fetchone()
            if not row:
                return JsonResponse({'success': False, 'error': 'Reporte no existe'})
            riesgo_id, nro_riesgo, estudiante = row
            # Asignar al director o psicólogo (rol 2 o 3)
            cursor.execute("""
                INSERT INTO alerta_riesgo (id_reporte, id_usuario_destino, nivel_riesgo, mensaje_alerta, prioridad)
                SELECT %s, id_usuario, %s, %s, %s
                FROM usuario WHERE id_rol IN (2,3) LIMIT 1
            """, [id_reporte, riesgo_id, f'Alerta manual generada para {estudiante}', 3])
            return JsonResponse({'success': True})
    return JsonResponse({'success': False, 'error': 'Método no permitido'})