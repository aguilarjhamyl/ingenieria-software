# chatbot/models.py
from django.db import models
from usuarios.models import Usuario

class ChatbotConversacion(models.Model):
    id_conversacion = models.AutoField(primary_key=True)
    session_id = models.UUIDField(blank=True, null=True)
    nombres_estudiante = models.CharField(max_length=200, blank=True, null=True)
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, db_column='id_usuario', blank=True, null=True)
    inicio_conversacion = models.DateTimeField(auto_now_add=True)
    fin_conversacion = models.DateTimeField(blank=True, null=True)
    canal = models.CharField(max_length=50, default='web')
    class Meta:
        managed = False
        db_table = 'chatbot_conversacion'

class ChatbotMensaje(models.Model):
    id_mensaje = models.AutoField(primary_key=True)
    id_conversacion = models.ForeignKey(ChatbotConversacion, on_delete=models.CASCADE, db_column='id_conversacion')
    emisor = models.CharField(max_length=20)
    mensaje = models.TextField()
    intencion_detectada = models.CharField(max_length=100, blank=True, null=True)
    entidades_extraidas = models.JSONField(blank=True, null=True)
    analisis_sentimiento = models.JSONField(blank=True, null=True)
    requiere_atencion_humana = models.BooleanField(default=False)
    timestamp_mensaje = models.DateTimeField(auto_now_add=True)
    class Meta:
        managed = False
        db_table = 'chatbot_mensaje'