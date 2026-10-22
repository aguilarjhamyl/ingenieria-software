# analisis_facial/models.py
from django.db import models
from reportes.models import Curso, ReporteIncidenteEscolar, NivelRiesgo

class AnalisisFacialIa(models.Model):
    id_analisis = models.AutoField(primary_key=True)
    id_curso = models.ForeignKey(Curso, on_delete=models.CASCADE, db_column='id_curso')
    nombres_estudiante = models.CharField(max_length=200, blank=True, null=True)
    id_reporte = models.ForeignKey(ReporteIncidenteEscolar, on_delete=models.SET_NULL, db_column='id_reporte', blank=True, null=True)
    emociones = models.JSONField(blank=True, null=True)
    afecto_predominante = models.CharField(max_length=50, blank=True, null=True)
    reactividad_emocional = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    expresion_facial = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    puntaje_riesgo_emocional = models.IntegerField(blank=True, null=True, default=None)
    nivel_riesgo_detectado = models.ForeignKey(NivelRiesgo, on_delete=models.CASCADE, db_column='nivel_riesgo_detectado', blank=True, null=True)
    frames_analizados = models.IntegerField(blank=True, null=True)
    duracion_segundos = models.IntegerField(blank=True, null=True)
    metadata = models.JSONField(blank=True, null=True)
    fecha_analisis = models.DateTimeField(auto_now_add=True)
    class Meta:
        managed = False
        db_table = 'analisis_facial_ia'

class BitacoraEmociones(models.Model):
    id_bitacora = models.AutoField(primary_key=True)
    id_analisis = models.ForeignKey(AnalisisFacialIa, on_delete=models.CASCADE, db_column='id_analisis')
    timestamp_frame = models.DateTimeField()
    emocion_dominante = models.CharField(max_length=50, blank=True, null=True)
    intensidad = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    confidence = models.DecimalField(max_digits=5, decimal_places=2, blank=True, null=True)
    class Meta:
        managed = False
        db_table = 'bitacora_emociones'