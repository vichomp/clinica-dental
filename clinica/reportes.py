# clinica/reports.py
from django.db.models import Sum, Count, Q
from django.utils import timezone
from datetime import timedelta
from .models import Cita, Pago, PrestacionCita, Profesional, Sucursal, Paciente  # ← Agregar Paciente aquí

def reporte_ocupacion_profesional(profesional_id, fecha_inicio, fecha_fin):
    """
    Reporte de ocupación de un profesional en un período
    """
    citas = Cita.objects.filter(
        profesional_id=profesional_id,
        fecha__range=[fecha_inicio, fecha_fin]
    ).select_related('paciente', 'box')
    
    total_citas = citas.count()
    citas_completadas = citas.filter(estado='completada').count()
    tasa_ocupacion = (citas_completadas / total_citas * 100) if total_citas > 0 else 0
    
    return {
        'total_citas': total_citas,
        'citas_completadas': citas_completadas,
        'tasa_ocupacion': round(tasa_ocupacion, 2),
        'citas': citas
    }

def reporte_produccion(sucursal_id, mes, año):
    """
    Reporte de producción (ingresos) por sucursal
    """
    pagos = Pago.objects.filter(
        cita__sucursal_id=sucursal_id,
        fecha_pago__month=mes,
        fecha_pago__year=año
    ).select_related('cita__paciente', 'cita__profesional')
    
    total_ingresos = pagos.aggregate(total=Sum('monto'))['total'] or 0
    total_pagos = pagos.count()
    
    return {
        'total_ingresos': total_ingresos,
        'total_pagos': total_pagos,
        'pagos': pagos
    }

def reporte_inasistencias(sucursal_id, fecha_inicio, fecha_fin):
    """
    Reporte de inasistencias por sucursal
    """
    inasistencias = Cita.objects.filter(
        sucursal_id=sucursal_id,
        fecha__range=[fecha_inicio, fecha_fin],
        estado__in=['no_asistio', 'cancelada']
    ).select_related('paciente', 'profesional')
    
    total_inasistencias = inasistencias.count()
    
    return {
        'total_inasistencias': total_inasistencias,
        'inasistencias': inasistencias
    }

def reporte_top_tratamientos(sucursal_id, fecha_inicio, fecha_fin):
    """
    Reporte de tratamientos más solicitados
    """
    tratamientos = PrestacionCita.objects.filter(
        cita__sucursal_id=sucursal_id,
        cita__fecha__range=[fecha_inicio, fecha_fin]
    ).values('tratamiento__nombre').annotate(
        total=Sum('cantidad'),
        ingresos=Sum('precio_unitario')
    ).order_by('-total')
    
    return tratamientos

def dashboard_metrics():
    """
    Métricas rápidas para dashboard
    """
    hoy = timezone.now().date()
    inicio_mes = hoy.replace(day=1)
    
    return {
        'citas_hoy': Cita.objects.filter(fecha=hoy).count(),
        'citas_mes': Cita.objects.filter(fecha__gte=inicio_mes).count(),
        'ingresos_mes': Pago.objects.filter(fecha_pago__gte=inicio_mes).aggregate(total=Sum('monto'))['total'] or 0,
        'pacientes_totales': Paciente.objects.count(),  # ← Ahora sí funcionará
        'inasistencias_mes': Cita.objects.filter(fecha__gte=inicio_mes, estado='no_asistio').count()
    }