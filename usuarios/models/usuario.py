from django.contrib.auth.models import AbstractUser
from django.db import models

class Usuario(AbstractUser):
    email = models.EmailField('e-mail', unique=True)
    
    telefone = models.CharField(
        'telefone',
        max_length=20,
        blank=True,
        null=True,
        help_text="Número de telefone com DDD (ex: 5562999999999)."
    )

    class Meta:
        verbose_name = 'Usuário'
        verbose_name_plural = 'Usuários'

        ordering = ['username']

        def __str__(self):
            return self.username