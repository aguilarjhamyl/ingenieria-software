# reportes/models.py
from django.db import models
from django.contrib.postgres.fields import ArrayField

class Nivel(models.Model):
    id_nivel = models.AutoField(primary_key=True)
    nombre_nivel = models.CharField(unique=True, max_length=50)
    descripcion = models.CharField(max_length=255, blank=True, null=True)  # ← campo faltante
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'nivel'

    def __str__(self):
        return self.nombre_nivel

class Curso(models.Model):
    id_curso = models.AutoField(primary_key=True)
    id_nivel = models.ForeignKey(Nivel, on_delete=models.CASCADE, db_column='id_nivel')
    nro_grado = models.IntegerField()
    paralelo = models.CharField(max_length=2)
    nombre_completo = models.CharField(max_length=50, blank=True, null=True, editable=False)

    class Meta:
        managed = False
        db_table = 'curso'

    def __str__(self):
        # Intentar obtener el nombre_completo generado por la BD
        if hasattr(self, 'nombre_completo') and self.nombre_completo:
            return self.nombre_completo
        # Fallback en caso de que no esté cargado (ej. objeto recién creado)
        nivel_nombre = self.id_nivel.nombre_nivel if self.id_nivel else ''
        return f"{nivel_nombre} {self.nro_grado}° {self.paralelo}".strip()

class TipoIncidente(models.Model):
    id_tipo_incidente = models.AutoField(primary_key=True)
    nombre = models.CharField(unique=True, max_length=100)
    descripcion = models.TextField(blank=True, null=True)
    nivel_riesgo_base = models.IntegerField(default=0)   # ← campo faltante
    categoria = models.CharField(max_length=50, blank=True, null=True)
    palabras_clave = models.JSONField(default=list, blank=True)  # array text
    activo = models.BooleanField(default=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)
    palabras_clave = ArrayField(models.CharField(max_length=100), blank=True, default=list)

    class Meta:
        managed = False
        db_table = 'tipo_incidente'

    def __str__(self):
        return self.nombre

class Frecuencia(models.Model):
    id_frecuencia = models.AutoField(primary_key=True)
    nombre_frecuencia = models.CharField(unique=True, max_length=50)
    descripcion = models.CharField(max_length=100, blank=True, null=True)
    ponderacion = models.IntegerField(default=0)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_modificacion = models.DateTimeField(auto_now=True)

    class Meta:
        managed = False
        db_table = 'frecuencia'

class NivelRiesgo(models.Model):
    id_riesgo = models.AutoField(primary_key=True)
    nombre_riesgo = models.CharField(unique=True, max_length=50)
    color_riesgo = models.CharField(max_length=7)
    nro_riesgo = models.IntegerField(unique=True)
    requiere_accion_inmediata = models.BooleanField(default=False)
    puntaje_minimo = models.IntegerField(default=0)
    puntaje_maximo = models.IntegerField(default=100)

    class Meta:
        managed = False
        db_table = 'nivel_riesgo'

class ReporteIncidenteEscolar(models.Model):
    id_reporte = models.AutoField(primary_key=True)
    nombres_estudiante = models.CharField(max_length=200)
    id_curso = models.ForeignKey(Curso, on_delete=models.CASCADE, db_column='id_curso')
    id_tipo_incidente = models.ForeignKey(TipoIncidente, on_delete=models.CASCADE, db_column='id_tipo_incidente')
    id_frecuencia = models.ForeignKey(Frecuencia, on_delete=models.CASCADE, db_column='id_frecuencia')
    lugar = models.CharField(max_length=255, blank=True, null=True)
    fecha_hora = models.DateTimeField(blank=True, null=True)
    titulo_reporte = models.CharField(max_length=200, blank=True, null=True)
    descripcion_previa = models.TextField(blank=True, null=True)
    puntaje_riesgo_calculado = models.IntegerField(blank=True, null=True)
    nivel_riesgo_fk = models.ForeignKey(NivelRiesgo, on_delete=models.CASCADE, db_column='nivel_riesgo_fk', blank=True, null=True)
    ip_origen = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.TextField(blank=True, null=True)
    fecha_reporte = models.DateTimeField(auto_now_add=True)
    class Meta:
        managed = False
        db_table = 'reporte_incidente_escolar'

class DetalleIncidenteEscolar(models.Model):
    id_detalle = models.AutoField(primary_key=True)
    id_reporte = models.ForeignKey(ReporteIncidenteEscolar, on_delete=models.CASCADE, db_column='id_reporte')
    razon_principal = models.CharField(max_length=500)
    descripcion_detalle = models.TextField()
    confirmacion_veracidad = models.BooleanField(default=False)
    ruta_evidencia = models.CharField(max_length=500, blank=True, null=True)
    nombre_archivo_evidencia = models.CharField(max_length=255, blank=True, null=True)
    tipo_archivo_evidencia = models.CharField(max_length=50, blank=True, null=True)
    tamanio_archivo_evidencia = models.IntegerField(blank=True, null=True)
    class Meta:
        managed = False
        db_table = 'detalle_incidente_escolar'