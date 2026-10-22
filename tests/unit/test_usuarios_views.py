import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model
from usuarios.models import Rol

User = get_user_model()

@pytest.mark.django_db
def test_editar_perfil_get(admin_client):
    url = reverse('editar_perfil')
    response = admin_client.get(url)
    assert response.status_code == 200

@pytest.mark.django_db
def test_editar_perfil_post(admin_client, admin_user):
    url = reverse('editar_perfil')
    response = admin_client.post(url, {
        'nombres': 'Nuevo Nombre',
        'ap_paterno': 'Perez',
        'correo': admin_user.correo,
        'telefono': '123456789'
    })
    assert response.status_code == 302
    admin_user.refresh_from_db()
    assert admin_user.nombres == 'Nuevo Nombre'

@pytest.mark.django_db
def test_cambiar_password_get(admin_client):
    url = reverse('cambiar_password')
    response = admin_client.get(url)
    assert response.status_code == 200

@pytest.mark.django_db
def test_cambiar_password_post(admin_client, admin_user):
    url = reverse('cambiar_password')
    response = admin_client.post(url, {
        'old_password': 'admin123',
        'new_password1': 'nueva123',
        'new_password2': 'nueva123',
    })
    assert response.status_code == 302
    # Verificar con un cliente nuevo
    from django.test import Client
    c = Client()
    assert c.login(username=admin_user.correo, password='nueva123')

@pytest.mark.django_db
def test_usuario_list_view(admin_client):
    url = reverse('usuarios:usuario_list')
    response = admin_client.get(url)
    assert response.status_code == 200

@pytest.mark.django_db
def test_roles_only_expose_activation_action(admin_client, director_user):
    response = admin_client.get(reverse('usuarios:rol_list'))

    assert response.status_code == 200
    assert b'Desactivar' in response.content
    table_rows = response.content.split(b'<tbody>')[1].split(b'</tbody>')[0]
    assert b'/nuevo/' not in table_rows
    assert b'button-editar' not in table_rows
    assert b'button-eliminar' not in table_rows

    role = director_user.id_rol
    toggle_response = admin_client.post(reverse('usuarios:rol_toggle', args=[role.pk]))

    assert toggle_response.status_code == 302
    role.refresh_from_db()
    assert role.activo is False


@pytest.mark.django_db
def test_deactivated_role_ends_existing_session(admin_client, director_client, director_user):
    admin_client.post(reverse('usuarios:rol_toggle', args=[director_user.id_rol_id]))

    response = director_client.get(reverse('dashboard'))

    assert response.status_code == 302
    assert response.url.startswith('/login/')


@pytest.mark.django_db
def test_administrator_role_cannot_be_deactivated(admin_client, admin_user):
    response = admin_client.post(
        reverse('usuarios:rol_toggle', args=[admin_user.id_rol_id])
    )

    assert response.status_code == 302
    admin_user.id_rol.refresh_from_db()
    assert admin_user.id_rol.activo is True