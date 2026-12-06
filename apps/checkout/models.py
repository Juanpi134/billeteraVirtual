from django.db import models
import uuid
from decimal import Decimal
from django.conf import settings
from apps.authentication.models import PerfilComercio

# Create your models here.
class Orden(models.Model):
    class Estado(models.TextChoices):
        PENDIENTE = 'PENDIENTE', 'Pendiente'
        PAGADA = 'PAGADA', 'Pagada'
        CANCELADA = 'CANCELADA', 'Cancelada'
        REEMBOLSADA = 'REEMBOLSADA', 'Reembolsada'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    comercio = models.ForeignKey(PerfilComercio, on_delete=models.CASCADE, related_name='ordenes')
    pagador = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name='ordenes_pagadas' )
    monto_bruto = models.DecimalField(max_digits=14, decimal_places=2)
    comision = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal('0.00'))
    monto_neto = models.DecimalField(max_digits=14, decimal_places=2)
    moneda = models.CharField(max_length=3, default='ARS')
    descripcion = models.CharField(max_length=200)
    external_reference = models.CharField(max_length=100, null=True, blank=True)
    token_cobro = models.CharField(max_length=64, unique=True, default=uuid.uuid4)
    estado = models.CharField(max_length=15, choices=Estado.choices, default=Estado.PENDIENTE)
    expires_at = models.DateTimeField()
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta: 
        db_table = 'ordenes'

class IntentoWebhook(models.Model):
    class Estado(models.TextChoices): 
        PENDIENTE = 'PENDIENTE', 'Pendiente' 
        ENTREGADO = 'ENTREGADO', 'Entregado' 
        FALLIDO = 'FALLIDO', 'Fallido'

        id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False) 
        orden = models.ForeignKey(Orden, on_delete=models.CASCADE, related_name='intentos_webhook') 
        evento = models.CharField(max_length=50, default='payment.confirmed') 
        payload = models.JSONField() 
        status_code = models.IntegerField(null=True, blank=True) 
        estado = models.CharField(max_length=15, choices=Estado.choices, default=Estado.PENDIENTE)
        reintentos = models.IntegerField(default=0)
        proximo_intento = models.DateTimeField(null=True, blank=True)
        created_at = models.DateTimeField(auto_now_add=True)

    class Meta: 
        db_table = 'intentos_webhook'