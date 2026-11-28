from django.conf import settings
from django.db import models


class Tarefa(models.Model):
    
    class Status(models.TextChoices):
    
        PENDENTE = 'PENDENTE', 'Pendente'
        EM_ANDAMENTO = 'EM_ANDAMENTO', 'Em andamento'
        CONCLUIDA = 'CONCLUIDA', 'Concluída'
        NAO_CONCLUIDA = 'NAO_CONCLUIDA', 'Não concluída'

    class Prioridade(models.TextChoices):
    
        BAIXA = 'BAIXA', 'Baixa'
        MEDIA = 'MEDIA', 'Média'
        ALTA = 'ALTA', 'Alta'

    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='tarefas',
        verbose_name='usuário',
    )
    
    area = models.ForeignKey(
        'agenda.Area',
        on_delete=models.SET_NULL,
        related_name='tarefas',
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
        default=Status.PENDENTE,
    )
    
    prioridade = models.CharField(
        'prioridade',
        max_length=10,
        choices=Prioridade.choices,
        default=Prioridade.MEDIA,
    )
    
    data_cadastro = models.DateTimeField('data de cadastro', auto_now_add=True)
    
    data_encerramento = models.DateTimeField(
        'data de encerramento',
        blank=True,
        null=True,
    )
    
    data_conclusao = models.DateTimeField(
        'data de conclusão',
        blank=True,
        null=True,
    )

    class Meta:
        verbose_name = 'Tarefa'
        verbose_name_plural = 'Tarefas'
        ordering = ['data_encerramento', '-prioridade', 'nome']

    def __str__(self):
        return self.nome