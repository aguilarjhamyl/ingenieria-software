import pytest
from django.urls import reverse
from django.contrib.auth import get_user_model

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