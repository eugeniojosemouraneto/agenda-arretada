from datetime import datetime
from typing import Optional

from django import forms
from django.db.models import Q, QuerySet
from django.utils import timezone

from agenda.models import Area, Tarefa
from agenda.services import obter_fuso_local
from usuarios.models import Usuario

FORMATO_DATETIME_LOCAL = '%Y-%m-%dT%H:%M'


class TarefaForm(forms.Form):
    nome = forms.CharField(
        label='Título da tarefa',
        max_length=150,
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Ex: Revisar relatório, Enviar documentação',
                'autofocus': True,
            }
        ),
    )
    area = forms.ModelChoiceField(
        label='Área',
        queryset=Area.objects.none(),
        required=False,
        empty_label='Sem área vinculada',
    )
    prioridade = forms.ChoiceField(
        label='Prioridade',
        choices=Tarefa.Prioridade.choices,
        initial=Tarefa.Prioridade.MEDIA,
    )
    data_encerramento = forms.DateTimeField(
        label='Prazo limite (opcional)',
        required=False,
        input_formats=[FORMATO_DATETIME_LOCAL, '%Y-%m-%d %H:%M'],
        widget=forms.DateTimeInput(
            format=FORMATO_DATETIME_LOCAL,
            attrs={'type': 'datetime-local'},
        ),
    )
    status = forms.ChoiceField(
        label='Status',
        choices=Tarefa.Status.choices,
        required=False,
        initial=Tarefa.Status.PENDENTE,
    )
    descricao = forms.CharField(
        label='Descrição / Instruções',
        required=False,
        widget=forms.Textarea(
            attrs={
                'rows': 3,
                'placeholder': 'Detalhes, checklist mental ou links de apoio (opcional)',
            }
        ),
    )

    def __init__(
        self,
        *args,
        usuario: Usuario,
        area_atual_id: Optional[int] = None,
        **kwargs,
    ) -> None:
        super().__init__(*args, **kwargs)
        filtro_areas = Q(usuario=usuario, foi_arquivado=False)
        if area_atual_id is not None:
            filtro_areas |= Q(usuario=usuario, pk=area_atual_id)

        queryset_areas: QuerySet[Area] = Area.objects.filter(filtro_areas).order_by('nome')
        self.fields['area'].queryset = queryset_areas

    def clean_nome(self) -> str:
        nome: str = (self.cleaned_data.get('nome') or '').strip()
        if not nome:
            raise forms.ValidationError('O título da tarefa é obrigatório.')
        return nome

    def clean_descricao(self) -> str:
        return (self.cleaned_data.get('descricao') or '').strip()

    def clean_data_encerramento(self) -> Optional[datetime]:
        prazo: Optional[datetime] = self.cleaned_data.get('data_encerramento')
        if prazo is None:
            return None
        if timezone.is_naive(prazo):
            return timezone.make_aware(prazo, obter_fuso_local())
        return prazo