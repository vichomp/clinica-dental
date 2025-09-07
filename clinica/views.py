from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Q
from django.utils import timezone
from .models import UsuarioPersonalizado, Sucursal, Paciente, Cita, BoxAtencion, Tratamiento, PrestacionCita, Pago
from .forms import FormularioLoginPersonalizado, FormularioNuevaCita, FormularioNuevoPaciente

# Decorador para verificar roles
def rol_requerido(rol):
    def decorator(view_func):
        @user_passes_test(lambda u: u.is_authenticated and u.tipo_usuario == rol)
        def _wrapped_view(request, *args, **kwargs):
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator

# VISTA DE LOGIN
def vista_login(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = FormularioLoginPersonalizado(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                return redirect('dashboard')
            else:
                messages.error(request, 'Usuario o contraseña incorrectos')
        else:
            messages.error(request, 'Error en el formulario')
    else:
        form = FormularioLoginPersonalizado()
    
    return render(request, 'login.html', {'form': form})

# VISTA DE LOGOUT
def vista_logout(request):
    logout(request)
    messages.success(request, 'Sesión cerrada correctamente')
    return redirect('login')

# VISTA DASHBOARD PRINCIPAL
@login_required
def dashboard(request):
    return render(request, 'dashboard.html', {'user': request.user})

# VISTAS DE AGENDA
@login_required
@rol_requerido('recepcion')
def agenda_sucursal(request):
    """Vista real de agenda para recepción"""
    fecha = request.GET.get('fecha', timezone.now().strftime('%Y-%m-%d'))
    
    # Convertir a objeto date
    try:
        fecha_obj = timezone.datetime.strptime(fecha, '%Y-%m-%d').date()
    except:
        fecha_obj = timezone.now().date()
        fecha = fecha_obj.strftime('%Y-%m-%d')
    
    # Obtener citas del día
    citas = Cita.objects.filter(fecha=fecha_obj).select_related(
        'paciente', 'profesional', 'box', 'sucursal'
    )
    
    # Obtener boxes
    boxes = BoxAtencion.objects.filter(activo=True)
    
    return render(request, 'agenda/agenda_sucursal.html', {
        'user': request.user,
        'fecha': fecha,
        'fecha_obj': fecha_obj,
        'citas': citas,
        'boxes': boxes,
        'total_citas': citas.count()
    })

@login_required  
@rol_requerido('profesional')
def agenda_profesional(request):
    """Vista de agenda para profesionales"""
    return render(request, 'agenda/agenda_profesional.html', {
        'user': request.user
    })

# VISTA ADMIN DASHBOARD
@login_required
@rol_requerido('administrador')
def admin_dashboard(request):
    """Vista de administración"""
    return render(request, 'admin/dashboard.html', {
        'user': request.user,
        'total_usuarios': UsuarioPersonalizado.objects.count(),
        'total_sucursales': Sucursal.objects.count()
    })

# VISTAS DE MÓDULOS
@login_required
def modulo_pacientes(request):
    """Vista real de gestión de pacientes"""
    pacientes = Paciente.objects.all().order_by('-creado_en')
    
    # Búsqueda
    query = request.GET.get('q')
    if query:
        pacientes = pacientes.filter(
            Q(nombres__icontains=query) |
            Q(apellidos__icontains=query) |
            Q(rut__icontains=query)
        )
    
    return render(request, 'modulos/pacientes.html', {
        'user': request.user,
        'pacientes': pacientes,
        'query': query or ''
    })

@login_required
def modulo_citas(request):
    return render(request, 'modulos/citas.html', {'user': request.user})

@login_required
def modulo_reportes(request):
    return render(request, 'modulos/reportes.html', {'user': request.user})

# VISTAS PARA AGENDAMIENTO
@login_required
@rol_requerido('recepcion')
def nueva_cita(request):
    """Vista para crear nueva cita"""
    if request.method == 'POST':
        form = FormularioNuevaCita(request.POST)
        if form.is_valid():
            cita = form.save(commit=False)
            cita.creado_por = request.user
            cita.sucursal = request.user.sucursal
            cita.save()
            messages.success(request, '✅ Cita agendada exitosamente')
            return redirect('agenda_sucursal')
    else:
        form = FormularioNuevaCita()
    
    return render(request, 'agenda/nueva_cita.html', {
        'form': form,
        'user': request.user
    })

@login_required
@rol_requerido('recepcion')
def nuevo_paciente(request):
    """Vista para crear nuevo paciente"""
    if request.method == 'POST':
        form = FormularioNuevoPaciente(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, '✅ Paciente registrado exitosamente')
            return redirect('nueva_cita')
    else:
        form = FormularioNuevoPaciente()
    
    return render(request, 'pacientes/nuevo_paciente.html', {
        'form': form,
        'user': request.user
    })

# VISTA PARA GESTIÓN DE CITAS
@login_required
def gestionar_cita(request, cita_id):
    """Vista para gestionar tratamientos y pagos de una cita"""
    cita = get_object_or_404(Cita, id=cita_id)
    
    # Lógica para agregar tratamientos
    if 'agregar_tratamiento' in request.POST:
        tratamiento_id = request.POST.get('tratamiento')
        cantidad = int(request.POST.get('cantidad', 1))
        tratamiento = get_object_or_404(Tratamiento, id=tratamiento_id)
        
        PrestacionCita.objects.create(
            cita=cita,
            tratamiento=tratamiento,
            cantidad=cantidad,
            precio_unitario=tratamiento.costo
        )
        messages.success(request, 'Tratamiento agregado correctamente')
    
    # Lógica para registrar pagos
    if 'registrar_pago' in request.POST:
        monto = float(request.POST.get('monto'))
        metodo = request.POST.get('metodo_pago')
        
        Pago.objects.create(
            cita=cita,
            monto=monto,
            metodo_pago=metodo,
            realizado_por=request.user
        )
        messages.success(request, 'Pago registrado correctamente')
    
    return render(request, 'citas/gestionar.html', {
        'cita': cita,
        'tratamientos': Tratamiento.objects.filter(activo=True),
        'user': request.user
    })
    
    
    # clinica/views.py - AGREGAR ESTAS VISTAS NUEVAS
@login_required
def ver_paciente(request, paciente_id):
    """Vista para ver detalles de un paciente"""
    paciente = get_object_or_404(Paciente, id=paciente_id)
    return render(request, 'pacientes/ver_paciente.html', {
        'user': request.user,
        'paciente': paciente
    })

@login_required
def editar_paciente(request, paciente_id):
    """Vista para editar un paciente"""
    paciente = get_object_or_404(Paciente, id=paciente_id)
    
    if request.method == 'POST':
        # Aquí iría la lógica para guardar los cambios
        messages.success(request, 'Paciente actualizado correctamente')
        return redirect('pacientes')
    
    return render(request, 'pacientes/editar_paciente.html', {
        'user': request.user,
        'paciente': paciente
    })
    
# clinica/views.py - MEJORAR LA VISTA eliminar_paciente
@login_required
def eliminar_paciente(request, paciente_id):
    """Vista propia para eliminar pacientes con confirmación"""
    paciente = get_object_or_404(Paciente, id=paciente_id)
    
    if request.method == 'POST':
        # Verificar que no tenga citas asociadas
        citas_asociadas = Cita.objects.filter(paciente=paciente).exists()
        
        if citas_asociadas:
            messages.error(request, '❌ No se puede eliminar el paciente porque tiene citas asociadas')
            return redirect('pacientes')
        
        # Eliminar el paciente
        paciente.delete()
        messages.success(request, '✅ Paciente eliminado correctamente')
        return redirect('pacientes')
    
    # Verificar si tiene citas antes de mostrar la confirmación
    citas_asociadas = Cita.objects.filter(paciente=paciente).exists()
    
    return render(request, 'pacientes/eliminar_paciente.html', {
        'paciente': paciente,
        'user': request.user,
        'tiene_citas': citas_asociadas
    })
    
# clinica/views.py - ACTUALIZAR LA VISTA modulo_citas
@login_required
def modulo_citas(request):
    """Vista real de gestión de citas"""
    citas = Cita.objects.all().select_related('paciente', 'profesional', 'box').order_by('-fecha', '-hora_inicio')
    
    # Filtros
    estado = request.GET.get('estado')
    if estado:
        citas = citas.filter(estado=estado)
    
    return render(request, 'modulos/citas.html', {
        'user': request.user,
        'citas': citas,
        'estado_filtro': estado or ''
    })