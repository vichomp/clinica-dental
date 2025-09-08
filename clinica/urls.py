# clinica/urls.py
from django.urls import path
from . import views

urlpatterns = [
    # CITAS
    path('citas/', views.lista_citas, name='lista_citas'),
    path('citas/nueva/', views.nueva_cita, name='nueva_cita'),
    path('citas/editar/<int:cita_id>/', views.editar_cita, name='editar_cita'),
    path('citas/eliminar/<int:cita_id>/', views.eliminar_cita, name='eliminar_cita'),
    
    # PACIENTES
    path('pacientes/', views.lista_pacientes, name='lista_pacientes'),
    path('pacientes/nuevo/', views.nuevo_paciente, name='nuevo_paciente'),
    path('pacientes/ver/<int:paciente_id>/', views.ver_paciente, name='ver_paciente'),
    path('pacientes/editar/<int:paciente_id>/', views.editar_paciente, name='editar_paciente'),
    
    # OTRAS
    path('agenda/profesional/', views.agenda_profesional, name='agenda_profesional'),
    path('agenda/sucursal/', views.agenda_sucursal, name='agenda_sucursal'),
    path('reportes/', views.reportes, name='reportes'),
    
    # DASHBOARD
    path('', views.dashboard, name='dashboard'),
]