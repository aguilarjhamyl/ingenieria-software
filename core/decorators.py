# core/decorators.py
from django.shortcuts import redirect
from django.urls import reverse

def redirect_authenticated(redirect_to='dashboard'):
    """
    Decorador para vistas públicas: si el usuario está autenticado,
    redirige a la URL especificada (por defecto 'dashboard').
    """
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            if request.user.is_authenticated:
                return redirect(redirect_to)
            return view_func(request, *args, **kwargs)
        return wrapper
    return decorator