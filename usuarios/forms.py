from django import forms
from .models import Rol, Usuario
from django.contrib.auth.hashers import make_password

class RolForm(forms.ModelForm):
    class Meta:
        model = Rol
        fields = ['nombre_rol', 'descripcion']
        widgets = {
            'nombre_rol': forms.TextInput(attrs={'class': 'form-control'}),
            'descripcion': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }

class UsuarioForm(forms.ModelForm):
    clave_hash = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Contraseña', required=False)
    confirmar_clave = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control'}), label='Confirmar contraseña', required=False)

    class Meta:
        model = Usuario
        fields = ['id_rol', 'nombres', 'ap_paterno', 'ap_materno', 'correo', 'telefono', 'estado']
        widgets = {
            'id_rol': forms.Select(attrs={'class': 'form-control'}),
            'nombres': forms.TextInput(attrs={'class': 'form-control'}),
            'ap_paterno': forms.TextInput(attrs={'class': 'form-control'}),
            'ap_materno': forms.TextInput(attrs={'class': 'form-control'}),
            'correo': forms.EmailInput(attrs={'class': 'form-control'}),
            'telefono': forms.TextInput(attrs={'class': 'form-control'}),
            'estado': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        pwd = cleaned_data.get('clave_hash')
        confirm = cleaned_data.get('confirmar_clave')
        if pwd and pwd != confirm:
            raise forms.ValidationError("Las contraseñas no coinciden")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        pwd = self.cleaned_data.get('clave_hash')
        if pwd:
            user.clave_hash = make_password(pwd)
        if commit:
            user.save()
        return user