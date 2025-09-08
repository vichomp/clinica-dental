# clinica/forms.py
from django import forms
from django.contrib.auth.forms import AuthenticationForm
from django.core.exceptions import ValidationError
from .models import Cita, Paciente, Tratamiento, BoxAtencion, UsuarioPersonalizado
from django.utils import timezone

class FormularioLoginPersonalizado(AuthenticationForm):
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Usuario',
            'autocomplete': 'username'
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Contraseña',
            'autocomplete': 'current-password'
        })
    )

# clinica/forms.py - Modifica FormularioNuevaCita
class FormularioNuevaCita(forms.ModelForm):
    class Meta:
        model = Cita
        fields = ['paciente', 'profesional', 'box', 'sucursal', 'fecha', 'hora_inicio', 'hora_fin', 'motivo']
        # ↑ Agrega 'sucursal' a la lista de campos ↑
        
        widgets = {
            'fecha': forms.DateInput(attrs={'type': 'date', 'min': timezone.now().date()}),
            'hora_inicio': forms.TimeInput(attrs={'type': 'time'}),
            'hora_fin': forms.TimeInput(attrs={'type': 'time'}),
            'motivo': forms.Textarea(attrs={'rows': 3, 'placeholder': 'Motivo de la consulta...'}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filtrar solo profesionales
        self.fields['profesional'].queryset = UsuarioPersonalizado.objects.filter(
            tipo_usuario='profesional'
        )
        # Filtrar boxes activos
        self.fields['box'].queryset = BoxAtencion.objects.filter(activo=True)
        # Filtrar sucursales activas (si aplica)
        # self.fields['sucursal'].queryset = Sucursal.objects.filter(activa=True)
        
        # Mejorar la apariencia de los campos
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'

class FormularioNuevoPaciente(forms.ModelForm):
    class Meta:
        model = Paciente
        fields = ['rut', 'nombres', 'apellidos', 'fecha_nacimiento', 'telefono', 'email', 'direccion']
        widgets = {
            'fecha_nacimiento': forms.DateInput(attrs={'type': 'date'}),
            'direccion': forms.Textarea(attrs={'rows': 2}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Mejorar la apariencia de los campos
        for field_name, field in self.fields.items():
            field.widget.attrs['class'] = 'form-control'
    
    def clean_rut(self):
        rut = self.cleaned_data.get('rut')
        if Paciente.objects.filter(rut=rut).exists():
            raise ValidationError("Este RUT ya está registrado en el sistema.")
        return rut

class FormularioBusquedaPaciente(forms.Form):
    q = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Buscar por nombre, apellido o RUT...'
        })
    )

class FormularioAgregarTratamiento(forms.Form):
    tratamiento = forms.ModelChoiceField(
        queryset=Tratamiento.objects.filter(activo=True),
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    cantidad = forms.IntegerField(
        initial=1,
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control'})
    )

class FormularioRegistrarPago(forms.Form):
    monto = forms.DecimalField(
        max_digits=10,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'})
    )
    metodo_pago = forms.ChoiceField(
        choices=[
            ('efectivo', 'Efectivo'),
            ('debito', 'Tarjeta Débito'),
            ('credito', 'Tarjeta Crédito'),
            ('transferencia', 'Transferencia'),
        ],
        widget=forms.Select(attrs={'class': 'form-control'})
    )