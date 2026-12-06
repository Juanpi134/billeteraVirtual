from django.db import models
import uuid
from decimal import Decimal
from django.conf import settings

# Create your models here.
class Billetera(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    usuario = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='billetera')
    moneda = models.CharField(max_length=3, default='ARS')
    saldo_disponible = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    saldo_bloqueado = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = 'billeteras'
        constraints = [
            # Regla de integridad crítica: el saldo disponible nunca puede ser negativo
            models.CheckConstraint(
              condition=models.Q(saldo_disponible__gte=Decimal('0.00')), name='check_saldo_disponible_positivo') 
        ]

class Transferencia(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = 'PENDIENTE', 'Pendiente'
        COMPLETADA = 'COMPLETADA', 'Completada'
        FALLIDA = 'FALLIDA', 'Fallida'
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    billetera_origen = models.ForeignKey(Billetera, on_delete=models.PROTECT, related_name='transferencias_enviadas')
    billetera_destino = models.ForeignKey(Billetera, on_delete=models.PROTECT, related_name='transferencias_recibidas')
    monto = models.DecimalField(max_digits=14, decimal_places=2)
    concepto = models.CharField(max_length=150, blank=True)
    idempotency_key = models.CharField(max_length=100, unique=True, null=True, blank=True)
    estado = models.CharField(max_length=15, choices=Estado.choices, default=Estado.PENDIENTE)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta: 
        db_table = 'transferencias'


class Movimiento(models.Model):
    class TipoMovimiento(models.TextChoices):
        DEPOSITO = 'DEPOSITO', 'Depósito de fondos'
        TRANSFERENCIA_ENV = 'TRANSFERENCIA_ENV', 'Transferencia enviada'
        TRANSFERENCIA_REC = 'TRANSFERENCIA_REC', 'Transferencia recibida'
        PAGO_ORDEN = 'PAGO_ORDEN', 'Pago de compra/orden'
        COBRO_ORDEN = 'COBRO_ORDEN', 'Cobro de venta'
        REEMBOLSO = 'REEMBOLSO', 'Reembolso'
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    billetera = models.ForeignKey(Billetera, on_delete=models.CASCADE, related_name='movimientos')
    tipo = models.CharField(max_length=20, choices=TipoMovimiento.choices)
    monto = models.DecimalField(max_digits=14, decimal_places=2) # Negativo en débitos, positivo en créditos
    balance_posterior = models.DecimalField(max_digits=14, decimal_places=2)
    referencia_tipo = models.CharField(max_length=30) # Ej: 'TRANSFERENCIA', 'ORDEN'
    referencia_id = models.UUIDField() # ID de la transferencia u orden que originó el registro
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = 'movimientos'
        ordering = ['-created_at']
