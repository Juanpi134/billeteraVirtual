from django.contrib import admin
from .models import Billetera, Transferencia, Movimiento

# Register your models here.
@admin.register(Billetera)
class BilleteraAdmin(admin.ModelAdmin):
    list_display = ('usuario', 'saldo_disponible', 'saldo_bloqueado', 'moneda', 'updated_at')
    search_fields = ('usuario__email', 'usuario__username')

@admin.register(Transferencia)
class TransferenciaAdmin(admin.ModelAdmin):
    list_display = ('id', 'billetera_origen', 'billetera_destino', 'monto', 'estado', 'created_at')
    list_filter = ('estado',)


@admin.register(Movimiento)
class MovimientoAdmin(admin.ModelAdmin):
    list_display = ('billetera', 'tipo', 'monto', 'balance_posterior', 'referencia_tipo', 'created_at')
    list_filter = ('tipo', 'referencia_tipo')
