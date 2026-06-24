# core/templatetags/risk_filters.py
from django import template
from django.utils.safestring import mark_safe

register = template.Library()

@register.filter
def risk_badge(risk_text):
    """
    Convierte el texto del nivel de riesgo en un badge HTML con color.
    Ejemplo: "Bajo" → <span class="badge-riesgo badge-bajo">Bajo</span>
    """
    if not risk_text:
        risk_text = 'Sin asignar'

    # Mapeo de niveles a clases CSS
    risk_classes = {
        'Bajo': 'badge-bajo',
        'Moderado': 'badge-moderado',
        'Medio-Alto': 'badge-medio-alto',
        'Alto': 'badge-alto',
        'Critico': 'badge-critico',
        'Crítico': 'badge-critico',  # Variante con tilde
    }

    cls = risk_classes.get(risk_text, 'badge-otros')
    return mark_safe(f'<span class="badge-riesgo {cls}">{risk_text}</span>')