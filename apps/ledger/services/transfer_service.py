from decimal import Decimal
from uuid import UUID
from django.db import transaction
from apps.ledger.models import Billetera, Transferencia, Movimiento
from apps.ledger.exceptions import ( SaldoInsuficienteError, TransferenciaInvalidaError, BilleteraNoEncontradaError )


class TransferService:
    @classmethod 
    def execute_transfer( cls, origen_id: UUID, destino_id: UUID, monto: Decimal, concepto: str = "", idempotency_key: str = None ) -> Transferencia:
        """ Ejecuta una transferencia P2P atómica entre dos billeteras. """
        # Validaciones de entrada
        if monto <= Decimal("0.00"):
            raise TransferenciaInvalidaError("El monto a transferir debe ser mayor a 0.")
        if origen_id == destino_id:
            raise TransferenciaInvalidaError("No es posible transferir dinero a la misma billetera.")
        # Idempotencia: si ya existe una transferencia completada con esa clave, la retornamos
        if idempotency_key: tx_existente = Transferencia.objects.filter( idempotency_key=idempotency_key, estado=Transferencia.Estado.COMPLETADA ).first()
        if tx_existente: return tx_existente

        with transaction.atomic():
            # 1. PREVENCIÓN DE DEADLOCKS: Ordenar siempre los IDs antes de bloquear
            ids_ordenados = sorted([origen_id, destino_id])
            billeteras_map = { b.id: b for b in Billetera.objects.select_for_update().filter(id__in=ids_ordenados) }

            if origen_id not in billeteras_map: raise BilleteraNoEncontradaError(f"Billetera de origen {origen_id} no existe.")

            if destino_id not in billeteras_map: raise BilleteraNoEncontradaError(f"Billetera de destino {destino_id} no existe.")

            billetera_origen = billeteras_map[origen_id] 
            billetera_destino = billeteras_map[destino_id]

            # 2. Validar fondos suficientes
            if billetera_origen.saldo_disponible < monto: raise SaldoInsuficienteError(f"Saldo insuficiente. Disponible: ${billetera_origen.saldo_disponible}, Requerido: ${monto}" )

            # 3. Registrar la Transferencia
            transferencia = Transferencia.objects.create( billetera_origen=billetera_origen,
                                                          billetera_destino=billetera_destino,
                                                            monto=monto, 
                                                            concepto=concepto, 
                                                            idempotency_key=idempotency_key, 
                                                            estado=Transferencia.Estado.COMPLETADA )
            # 4. Modificar balances en memoria y persistir
            billetera_origen.saldo_disponible -= monto
            billetera_origen.save(update_fields=['saldo_disponible', 'updated_at'])

            billetera_destino.saldo_disponible += monto
            billetera_destino.save(update_fields=['saldo_disponible', 'updated_at'])

            # 5. Generar partida doble en Movimientos (asiento contable)
            Movimiento.objects.bulk_create([
                Movimiento( billetera=billetera_origen, 
                           tipo=Movimiento.TipoMovimiento.TRANSFERENCIA_ENV,
                             monto=-monto, 
                             balance_posterior=billetera_origen.saldo_disponible,
                               referencia_tipo='TRANSFERENCIA', 
                               referencia_id=transferencia.id ),
                               Movimiento( billetera=billetera_destino,
                                           tipo=Movimiento.TipoMovimiento.TRANSFERENCIA_REC, 
                                           monto=monto, 
                                           balance_posterior=billetera_destino.saldo_disponible,
                                             referencia_tipo='TRANSFERENCIA', 
                                             referencia_id=transferencia.id )])
            return transferencia

