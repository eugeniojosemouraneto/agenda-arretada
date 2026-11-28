from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import CheckConstraint, F, Q


class Evento(models.Model):

    class Status(models.TextChoices):
    
        NAO_OCORREU = 'NAO_OCORREU', 'Não ocorreu'
        PARTICIPEI = 'PARTICIPEI', 'Participei'
        FALTEI = 'FALTEI', 'Faltei'
        CANCELADO = 'CANCELADO', 'Cancelado'

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='eventos',
        verbose_name='usuário',
    )
    
    area = models.ForeignKey(
        'agenda.Area',
        on_delete=models.SET_NULL,
        related_name='eventos',
        verbose_name='área',
        blank=True,
        null=True,
    )

    nome = models.CharField('nome', max_length=150)
    
    descricao = models.TextField('descrição', blank=True, default='')
    
    status = models.CharField(
        'status',
        max_length=20,
        choices=Status.choices,
        default=Status.NAO_OCORREU,
    )
    
    data_cadastro = models.DateTimeField('data de cadastro', auto_now_add=True)
    
    data_inicio = models.DateTimeField('data e hora de início')
    
    data_fim = models.DateTimeField('data e hora de fim', blank=True, null=True)
    
    dia_inteiro = models.BooleanField('dia inteiro', default=False)
    
    local_ou_link = models.CharField(
        'local ou link',
        max_length=255,
        blank=True,
        default='',
    )

    class Meta:
        verbose_name = 'Evento'
        verbose_name_plural = 'Eventos'
    
        ordering = ['data_inicio', 'nome']
    
        constraints = [
            CheckConstraint(
                condition=Q(data_fim__isnull=True) | Q(data_fim__gte=F('data_inicio')),
                name='check_evento_data_fim_maior_ou_igual_inicio',
            ),
        ]

    def clean(self):
        super().clean()
    
        if self.data_fim and self.data_inicio and self.data_fim < self.data_inicio:
            raise ValidationError(
                {'data_fim': 'A data/hora de fim deve ser maior ou igual à data/hora de início.'}
            )

    def __str__(self):
        return self.nome