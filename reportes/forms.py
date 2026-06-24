from django import forms
from .models import Nivel, Curso, TipoIncidente, Frecuencia, NivelRiesgo
from core.models import EstadoGeneral

class NivelForm(forms.ModelForm):
    class Meta:
        model = Nivel
        fields = ['nombre_nivel', 'descripcion']
        widgets = {
            'nombre_nivel': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

class CursoForm(forms.ModelForm):
    class Meta:
        model = Curso
        fields = ['id_nivel', 'nro_grado', 'paralelo']
        widgets = {
            'id_nivel': forms.Select(attrs={'class': 'form-control'}),
            'nro_grado': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 6}),
            'paralelo': forms.Select(attrs={'class': 'form-control'}, choices=[('A','A'),('B','B'),('C','C'),('D','D')]),
        }

# De forma similar para TipoIncidente, Frecuencia, NivelRiesgo, EstadoGeneral
# ... (puedes copiar la estructura, cambiando model y fields según corresponda)