# clinica/models.py
from django.contrib.auth.models import AbstractUser, Group, Permission
from django.db import models

# 1. PRIMERO MODELOS BÁSICOS (sin dependencias complejas)
class Sucursal(models.Model):
    nombre = models.CharField(max_length=100)
    direccion = models.TextField()
    telefono = models.CharField(max_length=20)
    activa = models.BooleanField(default=True)

    def __str__(self):
        return self.nombre

class BoxAtencion(models.Model):
    sucursal = models.ForeignKey(Sucursal, on_delete=models.CASCADE)
    numero = models.IntegerField()
    nombre = models.CharField(max_length=50)
    equipamiento = models.TextField(blank=True)
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"Box {self.numero} - {self.sucursal.nombre}"

class Paciente(models.Model):
    rut = models.CharField(max_length=12, unique=True)
    nombres = models.CharField(max_length=100)
    apellidos = models.CharField(max_length=100)
    fecha_nacimiento = models.DateField()
    telefono = models.CharField(max_length=20)
    email = models.EmailField(blank=True)
    direccion = models.TextField(blank=True)
    creado_en = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.nombres} {self.apellidos} ({self.rut})"

    def nombre_completo(self):
        return f"{self.nombres} {self.apellidos}"

class Tratamiento(models.Model):
    CODIGOS_PRESTACION = [
        ('001', 'Limpieza Dental'),
        ('002', 'Blanqueamiento'),
        ('003', 'Extracción'),
        ('004', 'Ortodoncia'),
        ('005', 'Implante Dental'),
        ('006', 'Consulta'),
        ('007', 'Radiografía'),
    ]
    
    codigo = models.CharField(max_length=10, choices=CODIGOS_PRESTACION)
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField()
    costo = models.DecimalField(max_digits=10, decimal_places=2)
    duracion_minutos = models.IntegerField()
    activo = models.BooleanField(default=True)

    def __str__(self):
        return f"{self.codigo} - {self.nombre} (${self.costo})"

# 2. MODELO CITA (usa strings para las relaciones que aún no se definen)
class Cita(models.Model):
    ESTADO_CHOICES = [
        ('programada', 'Programada'),
        ('confirmada', 'Confirmada'),
        ('completada', 'Completada'),
        ('cancelada', 'Cancelada'),
        ('no_asistio', 'No Asistió'),
    ]
    
    paciente = models.ForeignKey(Paciente, on_delete=models.CASCADE)
    profesional = models.ForeignKey('UsuarioPersonalizado', on_delete=models.CASCADE, limit_choices_to={'tipo_usuario': 'profesional'})
    box = models.ForeignKey(BoxAtencion, on_delete=models.CASCADE)
    sucursal = models.ForeignKey(Sucursal, on_delete=models.CASCADE)
    fecha = models.DateField()
    hora_inicio = models.TimeField()
    hora_fin = models.TimeField()
    estado = models.CharField(max_length=20, choices=ESTADO_CHOICES, default='programada')
    motivo = models.TextField()
    creado_por = models.ForeignKey('UsuarioPersonalizado', on_delete=models.CASCADE, related_name='citas_creadas')
    creado_en = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ['box', 'fecha', 'hora_inicio']

    def __str__(self):
        return f"{self.paciente} - {self.fecha} {self.hora_inicio}"

    @property
    def total_prestaciones(self):
        return sum(prestacion.subtotal for prestacion in self.prestaciones.all())
    
    @property
    def total_pagado(self):
        return sum(pago.monto for pago in self.pagos.all())
    
    @property
    def saldo_pendiente(self):
        return self.total_prestaciones - self.total_pagado
    
    @property
    def esta_pagada(self):
        return self.saldo_pendiente <= 0

# 3. MODELOS QUE DEPENDEN DE CITA
class PrestacionCita(models.Model):
    cita = models.ForeignKey(Cita, on_delete=models.CASCADE, related_name='prestaciones')
    tratamiento = models.ForeignKey(Tratamiento, on_delete=models.CASCADE)
    cantidad = models.IntegerField(default=1)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    observaciones = models.TextField(blank=True)

    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario

    def __str__(self):
        return f"{self.tratamiento.nombre} x{self.cantidad}"

class Pago(models.Model):
    METODOS_PAGO = [
        ('efectivo', 'Efectivo'),
        ('debito', 'Tarjeta Débito'),
        ('credito', 'Tarjeta Crédito'),
        ('transferencia', 'Transferencia'),
    ]
    
    cita = models.ForeignKey(Cita, on_delete=models.CASCADE, related_name='pagos')
    monto = models.DecimalField(max_digits=10, decimal_places=2)
    metodo_pago = models.CharField(max_length=20, choices=METODOS_PAGO)
    fecha_pago = models.DateTimeField(auto_now_add=True)
    comprobante = models.CharField(max_length=50, blank=True)
    realizado_por = models.ForeignKey('UsuarioPersonalizado', on_delete=models.CASCADE)

    def __str__(self):
        return f"Pago ${self.monto} - {self.cita.paciente}"

# 4. MODELO DE USUARIO AL FINAL (por las relaciones circulares)
class UsuarioPersonalizado(AbstractUser):
    TIPOS_USUARIO = [
        ('recepcion', 'Recepción'),
        ('profesional', 'Profesional'),
        ('administrador', 'Administrador'),
    ]
    
    tipo_usuario = models.CharField(max_length=20, choices=TIPOS_USUARIO, default='recepcion')
    telefono = models.CharField(max_length=20, blank=True)
    sucursal = models.ForeignKey(Sucursal, on_delete=models.SET_NULL, null=True, blank=True)
    
    # Related names únicos para evitar conflictos
    groups = models.ManyToManyField(
        Group,
        verbose_name='groups',
        blank=True,
        help_text='The groups this user belongs to.',
        related_name='usuariopersonalizado_groups',
        related_query_name='usuariopersonalizado',
    )
    user_permissions = models.ManyToManyField(
        Permission,
        verbose_name='user permissions',
        blank=True,
        help_text='Specific permissions for this user.',
        related_name='usuariopersonalizado_permissions',
        related_query_name='usuariopersonalizado',
    )

    def __str__(self):
        return f"{self.username} ({self.get_tipo_usuario_display()})"