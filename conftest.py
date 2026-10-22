import importlib

import pytest
from django.db import connection
from django.contrib.auth import get_user_model
from django.test import Client
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from usuarios.models import Rol
from reportes.models import Nivel, Curso, TipoIncidente, Frecuencia, NivelRiesgo, ReporteIncidenteEscolar
from alertas.models import AlertaRiesgo

# ============================================================
# NOTA: La base de datos de pruebas (test_sis_psicoemocional)
# ya contiene todos los datos iniciales (niveles, roles, cursos,
# tipos de incidente, frecuencias, etc.) porque se crea a partir
# de la plantilla 'template_psico_uepc'.
# Por lo tanto, NO se debe crear ni eliminar datos en esta fixture.
# ============================================================

@pytest.fixture(scope='session')
def django_db_setup(django_db_setup, django_db_blocker):
    """
    Configuración de la base de datos para pruebas.
    No se hace nada adicional, porque la BD de pruebas ya está
    poblada desde la plantilla.
    """
    with django_db_blocker.unblock():
        with connection.cursor() as cursor:
            for table in ('rol', 'frecuencia', 'nivel', 'nivel_riesgo'):
                cursor.execute(
                    f'ALTER TABLE {table} ADD COLUMN IF NOT EXISTS activo BOOLEAN NOT NULL DEFAULT TRUE'
                )
            active_risk_migration = importlib.import_module(
                'reportes.migrations.0005_active_risk_calculation'
            )
            cursor.execute(active_risk_migration.FORWARD_SQL)

# ===================== Fixtures de usuarios =====================
@pytest.fixture
def admin_user(django_db_setup):
    User = get_user_model()
    rol = Rol.objects.get(nombre_rol='Administrador')
    user, _ = User.objects.get_or_create(
        correo='admin_test@example.com',
        defaults={'nombres': 'AdminTest', 'id_rol': rol},
    )
    user.nombres = 'AdminTest'
    user.id_rol = rol
    user.estado = True
    user.set_password('admin123')
    user.save(update_fields=['nombres', 'id_rol', 'estado', 'password'])
    return user

@pytest.fixture
def director_user(django_db_setup):
    User = get_user_model()
    rol = Rol.objects.get(nombre_rol='Director')
    user, _ = User.objects.get_or_create(
        correo='director_test@example.com',
        defaults={'nombres': 'DirectorTest', 'id_rol': rol},
    )
    user.nombres = 'DirectorTest'
    user.id_rol = rol
    user.estado = True
    user.set_password('director123')
    user.save(update_fields=['nombres', 'id_rol', 'estado', 'password'])
    return user

@pytest.fixture
def psicologo_user(django_db_setup):
    User = get_user_model()
    rol = Rol.objects.get(nombre_rol='Psicologo')
    user, _ = User.objects.get_or_create(
        correo='psicologo_test@example.com',
        defaults={'nombres': 'PsicologoTest', 'id_rol': rol},
    )
    user.nombres = 'PsicologoTest'
    user.id_rol = rol
    user.estado = True
    user.set_password('psico123')
    user.save(update_fields=['nombres', 'id_rol', 'estado', 'password'])
    return user

@pytest.fixture
def admin_client(admin_user):
    client = Client()
    client.login(username='admin_test@example.com', password='admin123')
    return client

@pytest.fixture
def director_client(director_user):
    client = Client()
    client.login(username='director_test@example.com', password='director123')
    return client

@pytest.fixture
def psicologo_client(psicologo_user):
    client = Client()
    client.login(username='psicologo_test@example.com', password='psico123')
    return client

# ===================== Fixture para Selenium =====================
@pytest.fixture(scope='class')
def selenium_driver():
    options = Options()
    options.add_argument('--headless')
    driver = webdriver.Chrome(options=options)
    driver.implicitly_wait(5)
    yield driver
    driver.quit()

# ===================== Fixtures de datos de prueba =====================
@pytest.fixture
def tipo_incidente(db):
    return TipoIncidente.objects.create(nombre='Test Tipo', nivel_riesgo_base=50)

@pytest.fixture
def frecuencia(db):
    return Frecuencia.objects.create(nombre_frecuencia='Test Freq', ponderacion=10)

@pytest.fixture
def nivel_riesgo(db):
    return NivelRiesgo.objects.create(
        nombre_riesgo='Test Riesgo',
        color_riesgo='#000000',
        nro_riesgo=10,
        puntaje_minimo=0,
        puntaje_maximo=100
    )

@pytest.fixture
def curso(db):
    # Obtener o crear un curso sin tocar la columna generada 'nombre_completo'
    nivel = Nivel.objects.get(nombre_nivel='Primaria')
    curso, created = Curso.objects.get_or_create(
        id_nivel=nivel,
        nro_grado=1,
        paralelo='A'
    )
    if created:
        # Forzar la recarga para que el campo generado se calcule
        curso.refresh_from_db()
    return curso

@pytest.fixture
def reporte_con_alerta(db, curso, tipo_incidente, frecuencia):
    reporte = ReporteIncidenteEscolar.objects.create(
        nombres_estudiante='Test Alerta',
        id_curso=curso,
        id_tipo_incidente=tipo_incidente,
        id_frecuencia=frecuencia
    )
    reporte.refresh_from_db()
    return reporte

@pytest.fixture
def alerta_activa(db, reporte_con_alerta):
    alerta = AlertaRiesgo.objects.get(id_reporte=reporte_con_alerta)
    alerta.leida = False
    alerta.save()
    return alerta