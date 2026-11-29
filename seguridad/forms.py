from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import Group, Permission
from django.contrib.auth.password_validation import validate_password
from django import forms
from django.db.models import Q
from .roles import ROLES_NEGOCIO
from .models import Usuario


APPS_NEGOCIO = ['seguridad', 'services', 'barbers', 'appointments']
PERMISOS_NEGOCIO = Q(content_type__app_label__in=APPS_NEGOCIO) | Q(content_type__app_label='auth', codename__in=('view_group', 'change_group'))


class RolForm(forms.ModelForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['name'].disabled = True

    permissions = forms.ModelMultipleChoiceField(
        queryset=Permission.objects.filter(
            PERMISOS_NEGOCIO
        ).select_related('content_type').order_by('content_type__app_label', 'codename'),
        required=False,
        label='Permisos',
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Group
        fields = ('name', 'permissions')
        labels = {'name': 'Nombre del rol'}
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Cliente, Barbero o Administrador'}),
        }


class RolUnicoMixin:
    def clean_groups(self):
        grupos = self.cleaned_data['groups']
        if grupos.count() > 1:
            raise forms.ValidationError('Selecciona un solo rol de negocio.')
        return grupos


class UsuarioCrearForm(RolUnicoMixin, UserCreationForm):
    groups = forms.ModelMultipleChoiceField(
        queryset=Group.objects.filter(name__in=ROLES_NEGOCIO),
        required=False,
        label='Roles',
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Usuario
        fields = ('username', 'first_name', 'last_name', 'email', 'is_active', 'groups')
        labels = {
            'username': 'Nombre de usuario',
            'first_name': 'Nombre',
            'last_name': 'Apellido',
            'email': 'Correo electrónico',
            'is_active': 'Usuario activo',
        }


class ResetearPasswordForm(forms.Form):
    password1 = forms.CharField(label='Nueva contraseña', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirmar contraseña', widget=forms.PasswordInput)

    def clean_password1(self):
        password1 = self.cleaned_data.get('password1')
        validate_password(password1)
        return password1

    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get('password1')
        p2 = cleaned_data.get('password2')
        if p1 and p2 and p1 != p2:
            raise forms.ValidationError('Las contraseñas no coinciden.')
        return cleaned_data


class UsuarioEditarForm(RolUnicoMixin, forms.ModelForm):
    groups = forms.ModelMultipleChoiceField(
        queryset=Group.objects.filter(name__in=ROLES_NEGOCIO),
        required=False,
        label='Roles',
        widget=forms.CheckboxSelectMultiple,
    )

    class Meta:
        model = Usuario
        fields = ('username', 'first_name', 'last_name', 'email', 'is_active', 'groups')
        labels = {
            'username': 'Nombre de usuario',
            'first_name': 'Nombre',
            'last_name': 'Apellido',
            'email': 'Correo electrónico',
            'is_active': 'Usuario activo',
        }


class RegistroClienteForm(UserCreationForm):
    """Registro público: únicamente identidad y contraseña, sin privilegios."""
    class Meta:
        model = Usuario
        fields = ('username', 'first_name', 'last_name', 'email')
        labels = {
            'username': 'Nombre de usuario', 'first_name': 'Nombre',
            'last_name': 'Apellido', 'email': 'Correo electrónico',
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for nombre, campo in self.fields.items():
            campo.widget.attrs['class'] = 'form-control'
            if nombre in ('password1', 'password2'):
                campo.widget.attrs['autocomplete'] = 'new-password'
        self.fields['username'].widget.attrs['autocomplete'] = 'username'
        self.fields['email'].widget.attrs['autocomplete'] = 'email'

    def save(self):
        from .services import registrar_cliente
        return registrar_cliente(
            username=self.cleaned_data['username'], password=self.cleaned_data['password1'],
            first_name=self.cleaned_data['first_name'], last_name=self.cleaned_data['last_name'],
            email=self.cleaned_data['email'],
        )
