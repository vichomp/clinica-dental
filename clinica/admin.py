# clinica/admin.py
from django.contrib import admin
from .models import Paciente, Sucursal, BoxAtencion, Cita, Tratamiento, PrestacionCita, Pago

# Registrar todos los modelos en el admin
admin.site.register(Paciente)
admin.site.register(Sucursal)
admin.site.register(BoxAtencion)
admin.site.register(Cita)
admin.site.register(Tratamiento)
admin.site.register(PrestacionCita)
admin.site.register(Pago)