from django.contrib.auth import authenticate, login
from django.shortcuts import render, redirect
from django.contrib import messages
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.cache import never_cache
from django.core.cache import cache
from django.contrib.auth import logout
from django.shortcuts import redirect

def check_rate_limit(request, limit=5, period=60):
    ip = request.META.get('REMOTE_ADDR')
    key = f'login_attempts_{ip}'
    attempts = cache.get(key, 0)
    if attempts >= limit:
        return False
    cache.set(key, attempts + 1, period)
    return True

@csrf_protect
@never_cache
def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        if not check_rate_limit(request):
            messages.error(request, 'Demasiados intentos. Espere un minuto.')
            return render(request, 'login.html')
        email = request.POST.get('correo')
        password = request.POST.get('password')
        user = authenticate(request, username=email, password=password)
        if user:
            login(request, user)
            return redirect('dashboard')
        else:
            messages.error(request, 'Credenciales inválidas')
    return render(request, 'login.html')

def logout_view(request):
    logout(request)
    return redirect('index')
