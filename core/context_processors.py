# core/context_processors.py
from django.db.models import Count

def sidebar_counts(request):
    counts = {}
    if request.user.is_authenticated:
        # --- Alertas no leídas (desde app 'alertas') ---
        try:
            from alertas.models import AlertaRiesgo
            alertas_no_leidas = AlertaRiesgo.objects.filter(
                id_usuario_destino=request.user.id_usuario,
                leida=False
            ).count()
            counts['alertas_no_leidas'] = alertas_no_leidas
        except ImportError:
            counts['alertas_no_leidas'] = 0

        # --- Casos activos en seguimiento (desde 'reportes') ---
        try:
            from reportes.models import SeguimientoCaso
            # Según datos iniciales, el estado 'En seguimiento' tiene id_estado = 3
            casos_activos = SeguimientoCaso.objects.filter(
                id_estado=3  # ID del estado "En seguimiento"
            ).count()
            counts['casos_activos'] = casos_activos
        except ImportError:
            counts['casos_activos'] = 0

    return counts