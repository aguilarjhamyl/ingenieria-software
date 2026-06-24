# alertas/models.py
from django.db import models
from usuarios.models import Usuario
from reportes.models import ReporteIncidenteEscolar
from analisis_facial.models import AnalisisFacialIa

class AlertaRiesgo(models.Model):
    id_alerta = models.AutoField(primary_key=True)
    id_reporte = models.ForeignKey(ReporteIncidenteEscolar, on_delete=models.CASCADE, db_column='id_reporte', blank=True, null=True)
    id_analisis = models.ForeignKey(AnalisisFacialIa, on_delete=models.CASCADE, db_column='id_analisis', blank=True, null=True)
    id_usuario_destino = models.ForeignKey(Usuario, on_delete=models.CASCADE, db_column='id_usuario_destino')
    nivel_riesgo = models.IntegerField()
    mensaje_alerta = models.TextField()
    prioridad = models.IntegerField(default=1)
    leida = models.BooleanField(default=False)
    fecha_alerta = models.DateTimeField(auto_now_add=True)
    fecha_lectura = models.DateTimeField(blank=True, null=True)
    class Meta:
        managed = False
        db_table = 'alerta_riesgo'