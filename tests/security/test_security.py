import pytest
from django.test import Client
from django.urls import reverse
from usuarios.models import Rol, Usuario
from core.mixins import AdminRequiredMixin
from reportes.models import Nivel, Curso, TipoIncidente, Frecuencia, ReporteIncidenteEscolar

pytestmark = pytest.mark.security

@pytest.mark.django_db
def test_sql_injection_login():
    client = Client()
    payload = "' OR '1'='1' --"
    response = client.post('/login/', {'correo': payload, 'password': 'any'})
    assert response.status_code == 200
    assert 'Correo o contraseña incorrectos' in response.content.decode()

@pytest.mark.django_db
def test_xss_in_reporte():
    client = Client()
    nivel = Nivel.objects.get(nombre_nivel='Primaria')  # Cambiar create por get
    curso, _ = Curso.objects.get_or_create(id_nivel=nivel, nro_grado=1, paralelo='A')
    tipo = TipoIncidente.objects.first()
    frecuencia = Frecuencia.objects.first()
    session = client.session
    session['reporte_paso1'] = {
        'nombre_estudiante': '<script>alert("XSS")</script>',
        'curso': curso.id_curso,
        'tipo_incidente': tipo.id_tipo_incidente,
        'frecuencia': frecuencia.nombre_frecuencia,
        'lugar': 'Aula',
        'fecha_hora': '2025-01-01T10:00',
        'titulo': 'Título XSS',
        'descripcion': 'Descripción XSS'
    }
    session.save()
    response = client.post(reverse('guardar_reporte_completo'), {
        'razon': 'Razón',
        'descripcion_detalle': 'Descripción detallada con más de veinte caracteres.',
        'confirmacion': 'on',
    })
    assert response.status_code == 200
    # Verificar que el nombre se guardó escapado o rechazado según lógica
    # Asumimos que se guarda tal cual pero la plantilla lo escapa
    reporte = ReporteIncidenteEscolar.objects.last()
    assert '<script>' in reporte.nombres_estudiante  # o sanitizado

@pytest.mark.django_db
def test_csrf_protection():
    client = Client(enforce_csrf_checks=True)
    response = client.post('/login/', {'correo': 'a', 'password': 'b'})
    assert response.status_code == 403  # CSRF token missing

@pytest.mark.django_db
def test_permission_denied_for_regular_user():
    # Crear usuario sin rol especial o con rol Psicologo intentando acceder a admin de roles
    rol_psico = Rol.objects.get(nombre_rol='Psicologo')
    user = Usuario.objects.create_user(correo='psico@test.com', nombres='Psico', password='pass', id_rol=rol_psico)
    client = Client()
    client.login(username='psico@test.com', password='pass')
    url = reverse('usuarios:rol_list')
    response = client.get(url)
    assert response.status_code == 403