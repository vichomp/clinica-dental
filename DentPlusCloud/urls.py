"""
URL configuration for DentPlusCloud project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
# DentPlusCloud/urls.py
# DentPlusCloud/urls.py - AGREGAR ESTA LÍNEA
from django.contrib import admin
from django.urls import path
from clinica import views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', views.login_view, name='login'),
    path('logout/', views.vista_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Agenda por rol
    path('agenda/sucursal/', views.agenda_sucursal, name='agenda_sucursal'),
    path('agenda/profesional/', views.agenda_profesional, name='agenda_profesional'),
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # Módulos principales
    path('pacientes/', views.modulo_pacientes, name='pacientes'),
    path('citas/', views.modulo_citas, name='citas'),
    path('reportes/', views.modulo_reportes, name='reportes'),
    
    # URLs de CITAS (agrega las que faltan)
    path('agenda/nueva-cita/', views.nueva_cita, name='nueva_cita'),
    path('citas/editar/<int:cita_id>/', views.editar_cita, name='editar_cita'),  # ← ¡ESTA FALTABA!
    path('citas/eliminar/<int:cita_id>/', views.eliminar_cita, name='eliminar_cita'),  # ← También agrega esta
    
    path('pacientes/nuevo/', views.nuevo_paciente, name='nuevo_paciente'),
    path('', views.vista_login, name='inicio'),
    
    path('pacientes/ver/<int:paciente_id>/', views.ver_paciente, name='ver_paciente'),
    path('pacientes/editar/<int:paciente_id>/', views.editar_paciente, name='editar_paciente'),
    path('pacientes/eliminar/<int:paciente_id>/', views.eliminar_paciente, name='eliminar_paciente'),
]