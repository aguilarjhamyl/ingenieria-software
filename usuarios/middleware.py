from django.contrib.auth import logout
from django.shortcuts import redirect


class RequireActiveAccountAndRoleMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        user = request.user
        if user.is_authenticated and (
            not user.estado or not user.id_rol.activo
        ):
            logout(request)
            return redirect('login')
        return self.get_response(request)
