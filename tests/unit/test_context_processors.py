# tests/unit/test_context_processors.py
import pytest
from django.test import RequestFactory
from core.context_processors import sidebar_counts

@pytest.mark.django_db
def test_sidebar_counts_authenticated(admin_user):
    factory = RequestFactory()
    request = factory.get('/')
    request.user = admin_user
    context = sidebar_counts(request)
    # La clave real es 'alertas_no_leidas', no 'total_alertas_no_leidas'
    assert 'alertas_no_leidas' in context
    assert isinstance(context['alertas_no_leidas'], int)