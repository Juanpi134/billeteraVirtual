from django.db.models.signals import post_save
from django.dispatch import receiver
from .models import CustomUser, PerfilComercio 
from apps.ledger.models import Billetera

@receiver(post_save, sender=CustomUser)
def post_save_crear_billetera(sender, instance, created, **kwargs):
    if created:
        # 1. Toda cuenta nueva recibe su billetera en $0.00
        Billetera.objects.create(usuario=instance)
        # 2. Si el tipo seleccionado fue COMERCIO, inicializamos su perfil
        if instance.tipo == CustomUser.Tipo.COMERCIO:
            PerfilComercio.objects.create( usuario=instance, 
                                          razon_social=instance.username, 
                                          cuit=instance.documento or f"TEMP-{instance.id.hex[:8]}" 
                                          )