# clinica/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from .models import Cita, Paciente, BoxAtencion, UsuarioPersonalizado, Tratamiento
from .forms import (
    FormularioLoginPersonalizado, 
    FormularioNuevaCita, 
    FormularioNuevoPaciente,
    FormularioBusquedaPaciente,
    FormularioAgregarTratamiento,
    FormularioRegistrarPago
)

# ==================== VISTAS DE AUTENTICACIÓN ====================
def vista_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = FormularioLoginPersonalizado(request, data=request.POST)
        if form.is_valid():
            from django.contrib.auth import login
            user = form.get_user()
            login(request, user)
            messages.success(request, f'¡Bienvenido {user.get_full_name()}!')
            return redirect('dashboard')
    else:
        form = FormularioLoginPersonalizado()
    
    return render(request, 'login.html', {'form': form})

# ALIAS para compatibilidad con tu urls.py
def login_view(request):
    return vista_login(request)

@login_required
def vista_logout(request):
    from django.contrib.auth import logout
    logout(request)
    messages.success(request, 'Sesión cerrada correctamente.')
    return redirect('login')

# ==================== VISTAS PRINCIPALES ====================
@login_required
def dashboard(request):
    total_citas = Cita.objects.count()
    total_pacientes = Paciente.objects.count()
    citas_hoy = Cita.objects.filter(fecha=timezone.now().date()).count()
    
    proximas_citas = Cita.objects.filter(
        fecha__gte=timezone.now().date()
    ).order_by('fecha', 'hora_inicio')[:5]
    
    context = {
        'total_citas': total_citas,
        'total_pacientes': total_pacientes,
        'citas_hoy': citas_hoy,
        'proximas_citas': proximas_citas,
    }
    return render(request, 'dashboard.html', context)

# ==================== FUNCIONES FALTANTES QUE TU URLS.PY ESPERA ====================
@login_required
def admin_dashboard(request):
    """Dashboard administrativo"""
    return redirect('dashboard')

@login_required
def modulo_pacientes(request):
    """Módulo de pacientes - alias para lista_pacientes"""
    return lista_pacientes(request)

@login_required
def modulo_citas(request):
    """Módulo de citas - alias para lista_citas"""
    return lista_citas(request)

@login_required
def modulo_reportes(request):
    """Módulo de reportes"""
    return render(request, 'modules/reportes.html')

# ==================== VISTAS DE CITAS ====================
@login_required
def lista_citas(request):
    estado_filtro = request.GET.get('estado', '')
    citas = Cita.objects.all().order_by('-fecha', 'hora_inicio')
    
    if estado_filtro:
        citas = citas.filter(estado=estado_filtro)
    
    return render(request, 'modules/citas.html', {
        'citas': citas,
        'estado_filtro': estado_filtro
    })

# clinica/views.py - Actualiza la redirección
@login_required
def nueva_cita(request):
    if request.method == 'POST':
        form = FormularioNuevaCita(request.POST)
        if form.is_valid():
            try:
                cita = form.save(commit=False)
                cita.estado = 'programada'
                cita.creado_por = request.user  # ← ¡ESTA LÍNEA ES CLAVE!
                cita.save()
                messages.success(request, '✅ Cita creada exitosamente!')
                return redirect('citas')  # ← Cambia 'lista_citas' por 'citas'
            except Exception as e:
                messages.error(request, f'❌ Error al guardar: {str(e)}')
        else:
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'❌ {field}: {error}')
    else:
        form = FormularioNuevaCita()
    
    return render(request, 'agenda/nueva_cita.html', {'form': form})

@login_required
def editar_cita(request, cita_id):
    cita = get_object_or_404(Cita, id=cita_id)
    
    if request.method == 'POST':
        form = FormularioNuevaCita(request.POST, instance=cita)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Cita actualizada exitosamente!')
            return redirect('lista_citas')
        else:
            messages.error(request, '❌ Error al actualizar la cita.')
    else:
        form = FormularioNuevaCita(instance=cita)
    
    return render(request, 'agenda/editar_cita.html', {'form': form, 'cita': cita})

@login_required
def eliminar_cita(request, cita_id):
    cita = get_object_or_404(Cita, id=cita_id)
    
    if request.method == 'POST':
        cita.delete()
        messages.success(request, '✅ Cita eliminada exitosamente!')
        return redirect('lista_citas')
    
    return render(request, 'agenda/eliminar_cita.html', {'cita': cita})

# ==================== VISTAS DE PACIENTES ====================
@login_required
def lista_pacientes(request):
    form = FormularioBusquedaPaciente(request.GET or None)
    pacientes = Paciente.objects.all().order_by('apellidos', 'nombres')
    
    if form.is_valid():
        query = form.cleaned_data.get('q')
        if query:
            pacientes = pacientes.filter(
                Q(nombres__icontains=query) |
                Q(apellidos__icontains=query) |
                Q(rut__icontains=query)
            )
    
    return render(request, 'modules/pacientes.html', {
        'pacientes': pacientes,
        'form': form
    })

@login_required
def nuevo_paciente(request):
    if request.method == 'POST':
        form = FormularioNuevoPaciente(request.POST)
        if form.is_valid():
            paciente = form.save()
            messages.success(request, f'✅ Paciente {paciente.nombre_completo()} creado exitosamente!')
            return redirect('pacientes')
        else:
            messages.error(request, '❌ Error al crear el paciente.')
    else:
        form = FormularioNuevoPaciente()
    
    return render(request, 'pacientes/nuevo_paciente.html', {'form': form})

@login_required
def ver_paciente(request, paciente_id):
    paciente = get_object_or_404(Paciente, id=paciente_id)
    citas = Cita.objects.filter(paciente=paciente).order_by('-fecha', '-hora_inicio')
    return render(request, 'pacientes/ver_paciente.html', {
        'paciente': paciente,
        'citas': citas
    })

@login_required
def editar_paciente(request, paciente_id):
    paciente = get_object_or_404(Paciente, id=paciente_id)
    
    if request.method == 'POST':
        form = FormularioNuevoPaciente(request.POST, instance=paciente)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Paciente actualizado exitosamente!')
            return redirect('ver_paciente', paciente_id=paciente.id)
    else:
        form = FormularioNuevoPaciente(instance=paciente)
    
    return render(request, 'pacientes/editar_paciente.html', {'form': form, 'paciente': paciente})

@login_required
def eliminar_paciente(request, paciente_id):
    paciente = get_object_or_404(Paciente, id=paciente_id)
    
    if request.method == 'POST':
        paciente.delete()
        messages.success(request, '✅ Paciente eliminado exitosamente!')
        return redirect('lista_pacientes')
    
    return render(request, 'pacientes/eliminar_paciente.html', {'paciente': paciente})

# ==================== VISTAS DE AGENDA ====================
@login_required
def agenda_profesional(request):
    profesional_id = request.GET.get('profesional')
    fecha = request.GET.get('fecha', timezone.now().date())
    
    profesionales = UsuarioPersonalizado.objects.filter(tipo_usuario='profesional')
    citas = Cita.objects.all()
    
    if profesional_id:
        citas = citas.filter(profesional_id=profesional_id)
    if fecha:
        citas = citas.filter(fecha=fecha)
    
    context = {
        'profesionales': profesionales,
        'citas': citas,
        'fecha_seleccionada': fecha,
        'profesional_seleccionado': profesional_id,
    }
    return render(request, 'agenda_profesional.html', context)

@login_required
def agenda_sucursal(request):
    box_id = request.GET.get('box')
    fecha = request.GET.get('fecha', timezone.now().date())
    
    boxes = BoxAtencion.objects.filter(activo=True)
    citas = Cita.objects.all()
    
    if box_id:
        citas = citas.filter(box_id=box_id)
    if fecha:
        citas = citas.filter(fecha=fecha)
    
    context = {
        'boxes': boxes,
        'citas': citas,
        'fecha_seleccionada': fecha,
        'box_seleccionado': box_id,
    }
    return render(request, 'agenda_sucursal.html', context)

# ==================== VISTA DE INICIO ====================
def inicio(request):
    """Vista de inicio - redirige al login"""
    return redirect('login')