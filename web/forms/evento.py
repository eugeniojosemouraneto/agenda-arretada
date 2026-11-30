from datetime import datetime
from typing import Optional

from django import forms
from django.db.models import Q, QuerySet
from django.utils import timezone

from agenda.models import Area, Evento
from agenda.services import obter_fuso_local
from usuarios.models import Usuario

FORMATO_DATETIME_LOCAL = '%Y-%m-%dT%H:%M'


class EventoForm(forms.Form):
    nome = forms.CharField(
        label='Título do evento',
        max_length=150,
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Ex: Reunião de alinhamento, Consulta médica',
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
    data_inicio = forms.DateTimeField(
        label='Início',
        input_formats=[FORMATO_DATETIME_LOCAL, '%Y-%m-%d %H:%M'],
        widget=forms.DateTimeInput(
            format=FORMATO_DATETIME_LOCAL,
            attrs={'type': 'datetime-local'},
        ),
    )
    data_fim = forms.DateTimeField(
        label='Término',
        required=False,
        input_formats=[FORMATO_DATETIME_LOCAL, '%Y-%m-%d %H:%M'],
        widget=forms.DateTimeInput(
            format=FORMATO_DATETIME_LOCAL,
            attrs={'type': 'datetime-local'},
        ),
    )
    dia_inteiro = forms.BooleanField(
        label='Evento de dia inteiro (sem horário fixo)',
        required=False,
    )
    local_ou_link = forms.CharField(
        label='Local ou link da reunião',
        max_length=255,
        required=False,
        widget=forms.TextInput(
            attrs={
                'placeholder': 'Ex: Sala 204 ou https://meet.google.com/...',
            }
        ),
    )
    descricao = forms.CharField(
        label='Descrição / Pauta',
        required=False,
        widget=forms.Textarea(
            attrs={
                'rows': 3,
                'placeholder': 'Anotações, pauta ou observações (opcional)',
            }
        ),
    )
    status = forms.ChoiceField(
        label='Status',
        choices=Evento.Status.choices,
        required=False,
        initial=Evento.Status.NAO_OCORREU,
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
            raise forms.ValidationError('O título do evento é obrigatório.')
        return nome

    def clean_local_ou_link(self) -> str:
        return (self.cleaned_data.get('local_ou_link') or '').strip()

    def clean_descricao(self) -> str:
        return (self.cleaned_data.get('descricao') or '').strip()

    def clean(self) -> dict:
        cleaned_data: dict = super().clean()
        fuso_local = obter_fuso_local()

        data_inicio: Optional[datetime] = cleaned_data.get('data_inicio')
        data_fim: Optional[datetime] = cleaned_data.get('data_fim')
        dia_inteiro: bool = bool(cleaned_data.get('dia_inteiro'))

        if data_inicio is not None:
            if timezone.is_naive(data_inicio):
                data_inicio = timezone.make_aware(data_inicio, fuso_local)
            if dia_inteiro:
                data_inicio = data_inicio.replace(hour=0, minute=0, second=0, microsecond=0)
            cleaned_data['data_inicio'] = data_inicio

        if data_fim is not None:
            if timezone.is_naive(data_fim):
                data_fim = timezone.make_aware(data_fim, fuso_local)
            if dia_inteiro:
                data_fim = data_fim.replace(hour=23, minute=59, second=59, microsecond=0)
            cleaned_data['data_fim'] = data_fim
        elif data_inicio is not None and dia_inteiro:
            cleaned_data['data_fim'] = data_inicio.replace(
                hour=23, minute=59, second=59, microsecond=0
            )

        data_inicio_final: Optional[datetime] = cleaned_data.get('data_inicio')
        data_fim_final: Optional[datetime] = cleaned_data.get('data_fim')
        if (
            data_inicio_final is not None
            and data_fim_final is not None
            and data_fim_final < data_inicio_final
        ):
            self.add_error(
                'data_fim',
                'A data/hora de término não pode ser anterior ao início.',
            )

        return cleaned_data