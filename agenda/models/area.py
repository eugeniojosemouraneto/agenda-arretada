from django.conf import settings
from django.db import models
from django.db.models import UniqueConstraint
from django.db.models.functions import Lower


class Area(models.Model):
    
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='areas',
        verbose_name='usuário',
    )
    
    nome = models.CharField('nome', max_length=100)
    
    descricao = models.TextField('descrição', blank=True, default='')
    
    cor = models.CharField(
        'cor',
        max_length=7,
        blank=True,
        default='#3B82F6',
        help_text='Código hexadecimal da cor (ex: #3B82F6).',
    )
    
    data_cadastro = models.DateTimeField('data de cadastro', auto_now_add=True)
    
    foi_arquivado = models.BooleanField('foi arquivado', default=False)
    
    data_arquivamento = models.DateTimeField(
        'data de arquivamento',
        blank=True,
        null=True,
    )

    class Meta:
        verbose_name = 'Área'
        verbose_name_plural = 'Áreas'
        ordering = ['nome']
        constraints = [
            UniqueConstraint(
                Lower('nome'),
                'usuario',
                name='unique_area_nome_por_usuario_ci',
            ),
        ]

    def __str__(self):
        return self.nome