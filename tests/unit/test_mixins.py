import pytest
from django.test import RequestFactory
from django.contrib.auth.models import AnonymousUser
from django.http import HttpResponse
from core.mixins import AdminRequiredMixin, DirectorOrAdminRequiredMixin, PsicologoOrAdminRequiredMixin
from django.views.generic import View
from usuarios.models import Usuario, Rol

# Vistas dummy para probar los mixins
class DummyAdminView(AdminRequiredMixin, View):
    def get(self, request):
        return HttpResponse('OK')

class DummyDirectorView(DirectorOrAdminRequiredMixin, View):
    def get(self, request):
        return HttpResponse('OK')

class DummyPsicologoView(PsicologoOrAdminRequiredMixin, View):
    def get(self, request):
        return HttpResponse('OK')

# ===================== AdminRequiredMixin =====================
@pytest.mark.django_db
def test_admin_required_mixin_redirects_anonymous():
    factory = RequestFactory()
    request = factory.get('/')
    request.user = AnonymousUser()
    view = DummyAdminView()
    view.request = request
    response = view.dispatch(request)
    assert response.status_code == 302  # redirige a login

@pytest.mark.django_db
def test_admin_required_mixin_allows_admin(admin_user):
    factory = RequestFactory()
    request = factory.get('/')
    request.user = admin_user
    view = DummyAdminView()
    view.request = request
    response = view.dispatch(request)
    assert response.status_code == 200

@pytest.mark.django_db
def test_admin_required_mixin_denies_director(director_user):
    factory = RequestFactory()
    request = factory.get('/')
    request.user = director_user
    view = DummyAdminView()
    view.request = request
    with pytest.raises(Exception):  # PermissionDenied
        view.dispatch(request)

# ===================== DirectorOrAdminRequiredMixin =====================
@pytest.mark.django_db
def test_director_or_admin_mixin_redirects_anonymous():
    factory = RequestFactory()
    request = factory.get('/')
    request.user = AnonymousUser()
    view = DummyDirectorView()
    view.request = request
    response = view.dispatch(request)
    assert response.status_code == 302

@pytest.mark.django_db
def test_director_or_admin_mixin_allows_admin(admin_user):
    factory = RequestFactory()
    request = factory.get('/')
    request.user = admin_user
    view = DummyDirectorView()
    view.request = request
    response = view.dispatch(request)
    assert response.status_code == 200

@pytest.mark.django_db
def test_director_or_admin_mixin_allows_director(director_user):
    factory = RequestFactory()
    request = factory.get('/')
    request.user = director_user
    view = DummyDirectorView()
    view.request = request
    response = view.dispatch(request)
    assert response.status_code == 200

@pytest.mark.django_db
def test_director_or_admin_mixin_denies_psicologo(psicologo_user):
    factory = RequestFactory()
    request = factory.get('/')
    request.user = psicologo_user
    view = DummyDirectorView()
    view.request = request
    with pytest.raises(Exception):
        view.dispatch(request)

# ===================== PsicologoOrAdminRequiredMixin =====================
@pytest.mark.django_db
def test_psicologo_or_admin_mixin_redirects_anonymous():
    factory = RequestFactory()
    request = factory.get('/')
    request.user = AnonymousUser()
    view = DummyPsicologoView()
    view.request = request
    response = view.dispatch(request)
    assert response.status_code == 302

@pytest.mark.django_db
def test_psicologo_or_admin_mixin_allows_admin(admin_user):
    factory = RequestFactory()
    request = factory.get('/')
    request.user = admin_user
    view = DummyPsicologoView()
    view.request = request
    response = view.dispatch(request)
    assert response.status_code == 200

@pytest.mark.django_db
def test_psicologo_or_admin_mixin_allows_psicologo(psicologo_user):
    factory = RequestFactory()
    request = factory.get('/')
    request.user = psicologo_user
    view = DummyPsicologoView()
    view.request = request
    response = view.dispatch(request)
    assert response.status_code == 200

@pytest.mark.django_db
def test_psicologo_or_admin_mixin_denies_director(director_user):
    factory = RequestFactory()
    request = factory.get('/')
    request.user = director_user
    view = DummyPsicologoView()
    view.request = request
    with pytest.raises(Exception):
        view.dispatch(request)