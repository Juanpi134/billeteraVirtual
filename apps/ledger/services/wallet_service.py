from decimal import Decimal 
from uuid import UUID 
from django.db import transaction 
from apps.ledger.models import Billetera, Movimiento 
from apps.ledger.exceptions import TransferenciaInvalidaError, BilleteraNoEncontradaError


class WalletService: 
    @classmethod 
    def get_balance(cls, billetera_id: UUID) -> dict: 
        """Retorna el estado actual de los balances de la billetera.""" 
        try: 
            billetera = Billetera.objects.get(id=billetera_id) 
            return { 
           'saldo_disponible': billetera.saldo_disponible, 'saldo_bloqueado': billetera.saldo_bloqueado, 
           'moneda': billetera.moneda, 
           'total': billetera.saldo_disponible + billetera.saldo_bloqueado
        }
        except Billetera.DoesNotExist: raise BilleteraNoEncontradaError(f"No existe la billetera con ID {billetera_id}")

    @classmethod
    def depositar_saldo(cls, billetera_id: UUID, monto: Decimal, concepto: str = "Depósito de fondos") -> Movimiento:
        """
        Acredita saldo a una billetera de forma atómica y genera el asiento contable.
        """
        if monto <= Decimal("0.00"):
            raise TransferenciaInvalidaError("El monto a ingresar debe ser mayor a 0.")

        with transaction.atomic():
            try: 
                # Bloqueo de fila para evitar colisiones concurrentes
                billetera = Billetera.objects.select_for_update().get(id=billetera_id)
            except Billetera.DoesNotExist:
                raise BilleteraNoEncontradaError(f"Billetera {billetera_id} no encontrada.")
            # 1. Actualizar balance disponible
            billetera.saldo_disponible += monto
            billetera.save(update_fields=['saldo_disponible', 'updated_at'])

            # 2. Registrar el movimiento inmutable
            movimiento = Movimiento.objects.create( billetera=billetera,
                                                    tipo=Movimiento.TipoMovimiento.DEPOSITO,
                                                      monto=monto, 
                                                      balance_posterior=billetera.saldo_disponible,
                                                        referencia_tipo='DEPOSITO', 
                                                        referencia_id=billetera.id )
            return movimiento
