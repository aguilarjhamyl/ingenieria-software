# core/models.py
from django.db import models
from usuarios.models import Usuario
from reportes.models import ReporteIncidenteEscolar

class EstadoGeneral(models.Model):
    id_estado = models.AutoField(primary_key=True)
    nombre = models.CharField(max_length=50, unique=True)
    descripcion = models.CharField(max_length=255, blank=True, null=True)
    color = models.CharField(max_length=7, blank=True, null=True)
    aplica_reporte = models.BooleanField(default=True)
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'estado_general'

class HistorialEstadoReporte(models.Model):
    id_historial = models.AutoField(primary_key=True)
    id_reporte = models.ForeignKey(ReporteIncidenteEscolar, on_delete=models.CASCADE, db_column='id_reporte')
    id_estado = models.ForeignKey(EstadoGeneral, on_delete=models.CASCADE, db_column='id_estado')
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, db_column='id_usuario')
    observacion = models.TextField(blank=True, null=True)
    fecha_cambio = models.DateTimeField(auto_now_add=True)
    class Meta:
        managed = False
        db_table = 'historial_estado_reporte'

class SeguimientoCaso(models.Model):
    id_seguimiento = models.AutoField(primary_key=True)
    id_reporte = models.ForeignKey('reportes.ReporteIncidenteEscolar', on_delete=models.CASCADE, db_column='id_reporte')
    id_usuario_responsable = models.ForeignKey('usuarios.Usuario', on_delete=models.CASCADE, db_column='id_usuario_responsable')
    id_estado = models.ForeignKey('EstadoGeneral', on_delete=models.SET_NULL, null=True, db_column='id_estado')
    comentario = models.TextField(blank=True, null=True)
    fecha_estado = models.DateTimeField(auto_now_add=True)

    class Meta:
        managed = False
        db_table = 'seguimiento_caso'

class LogAcciones(models.Model):
    id_log = models.AutoField(primary_key=True)
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, db_column='id_usuario', blank=True, null=True)
    accion = models.CharField(max_length=100)
    tabla_afectada = models.CharField(max_length=100, blank=True, null=True)
    registro_id = models.IntegerField(blank=True, null=True)
    datos_anteriores = models.JSONField(blank=True, null=True)
    datos_nuevos = models.JSONField(blank=True, null=True)
    ip_origen = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    fecha_accion = models.DateTimeField(auto_now_add=True)
    class Meta:
        managed = False
        db_table = 'log_acciones'