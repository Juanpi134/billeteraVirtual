import uuid
from django.contrib.auth.models import AbstractUser
from django.db import models
from decimal import Decimal

class CustomUser(AbstractUser):
    class Tipo(models.TextChoices):
        FINAL = 'FINAL', 'Usuario Final'
        COMERCIO = 'COMERCIO', 'Comercio'

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    email = models.EmailField(unique=True)
    documento = models.CharField(max_length=20, unique=True, null=True, blank=True)
    tipo = models.CharField(max_length=10, choices=Tipo.choices, default=Tipo.FINAL)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    class Meta:
        db_table = 'usuarios'


class PerfilComercio(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    usuario = models.OneToOneField(CustomUser, on_delete=models.CASCADE, related_name='perfil_comercio')
    razon_social = models.CharField(max_length=150)
    cuit = models.CharField(max_length=15, unique=True)
    tasa_comision = models.DecimalField(max_digits=5, decimal_places=4, default=Decimal('0.0350'))
    api_key = models.CharField(max_length=64, unique=True, null=True, blank=True)
    webhook_url = models.URLField(max_length=255, null=True, blank=True)
    webhook_secret = models.CharField(max_length=64, null=True, blank=True)

    class Meta:
        db_table = 'perfiles_comercio'