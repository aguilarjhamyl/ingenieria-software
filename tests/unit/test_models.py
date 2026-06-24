import pytest
from django.contrib.auth import get_user_model
from usuarios.models import Rol
from reportes.models import Nivel, Curso, TipoIncidente, Frecuencia, NivelRiesgo
from core.models import EstadoGeneral

User = get_user_model()

@pytest.mark.django_db
def test_rol_creation():
    rol = Rol.objects.create(nombre_rol='TestRol', descripcion='Desc')
    assert rol.id_rol is not None

@pytest.mark.django_db
def test_usuario_create_with_password():
    rol = Rol.objects.get(nombre_rol='Administrador')
    user = User.objects.create_user(
        correo='user@unit.com',
        nombres='Unit',
        password='test123',
        id_rol=rol
    )
    # Cambio: el hash es bcrypt, no pbkdf2
    assert user.password.startswith('bcrypt_sha256')

@pytest.mark.django_db
def test_curso_str():
    nivel = Nivel.objects.get(nombre_nivel='Primaria')
    curso, _ = Curso.objects.get_or_create(
        id_nivel=nivel,
        nro_grado=1,
        paralelo='A'
    )
    # Recargar desde BD para que nombre_completo esté disponible
    curso.refresh_from_db()
    assert str(curso) == curso.nombre_completo

@pytest.mark.django_db
def test_tipo_incidente_defaults():
    tipo = TipoIncidente.objects.create(
        nombre='Test',
        nivel_riesgo_base=10,
        palabras_clave=[]  # lista vacía, no JSON string
    )
    assert tipo.activo is True

@pytest.mark.django_db
def test_frecuencia_ponderacion():
    freq = Frecuencia.objects.create(
        nombre_frecuencia='TestFreq',
        ponderacion=50
    )
    assert freq.ponderacion == 50

@pytest.mark.django_db
def test_nivel_riesgo_puntajes():
    # Usar get_or_create para evitar duplicado con nro_riesgo=3
    nr, _ = NivelRiesgo.objects.get_or_create(
        nro_riesgo=3,
        defaults={
            'nombre_riesgo': 'TestMedio',
            'color_riesgo': '#FF0000',
            'puntaje_minimo': 40,
            'puntaje_maximo': 60
        }
    )
    assert nr.nro_riesgo == 3

@pytest.mark.django_db
def test_estado_general_aplica_reporte():
    estado = EstadoGeneral.objects.create(
        nombre='TestEstado',
        aplica_reporte=True
    )
    assert estado.aplica_reporte is True