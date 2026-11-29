from datetime import (
    date, 
    datetime, 
    time, 
    timedelta,
    timezone as dt_timezone
)
from typing import (
    Literal,
    Optional, 
    TypedDict
)
from zoneinfo import ZoneInfo

from django.conf import settings
from django.db.models import (
    Case, 
    F, 
    IntegerField, 
    QuerySet, 
    Value, 
    When
)
from django.utils import timezone

from agenda.models import Evento, Tarefa
from agenda.services import listar_eventos

from usuarios.models import Usuario


ModoResumoSemanal = Literal[
    'PROXIMOS_7_DIAS', 
    'CALENDARIO'
]

class ResumoDoDia(TypedDict):
    data_referencia: date
    inicio_dia_utc: datetime
    fim_dia_utc: datetime
    tarefas_atrasadas: QuerySet[ Tarefa ]
    eventos_do_dia: QuerySet[ Evento ]
    tarefas_do_dia: QuerySet[ Tarefa ]

class DiaDaSemanaResumo(TypedDict):
    data: date
    inicio_dia_utc: datetime
    fim_dia_utc: datetime
    eventos: list[ Evento ]
    tarefas: list[ Tarefa ]


class ResumoSemanal(TypedDict):
    modo: ModoResumoSemanal
    data_referencia: date
    data_inicio: date
    data_fim: date
    inicio_semana_utc: datetime
    fim_semana_utc: datetime
    tarefas_atrasadas: QuerySet[ Tarefa ]
    eventos_da_semana: QuerySet[ Evento ]
    tarefas_da_semana: QuerySet[ Tarefa ]
    dias: list[ DiaDaSemanaResumo ]


def obter_fuso_local() -> ZoneInfo:
    
    nome_fuso: str = getattr(settings, 'TIME_ZONE', 'America/Sao_Paulo')
    
    return ZoneInfo(nome_fuso)


def converter_data_local_para_intervalo_utc(
    data_local: date
) -> tuple[ datetime, datetime ]:
    
    fuso_local: ZoneInfo = obter_fuso_local()

    inicio_local: datetime = datetime.combine(data_local, time.min, tzinfo=fuso_local)
    
    fim_local: datetime = datetime.combine(data_local, time.max, tzinfo=fuso_local)

    return (
        inicio_local.astimezone(dt_timezone.utc),
        fim_local.astimezone(dt_timezone.utc),
    )


def _ordenar_tarefas_por_prazo_e_prioridade(
    queryset: QuerySet[ Tarefa ]
) -> QuerySet[ Tarefa ]:
    
    peso_prioridade: Case = Case(
        When(prioridade=Tarefa.Prioridade.ALTA, then=Value(3)),
        When(prioridade=Tarefa.Prioridade.MEDIA, then=Value(2)),
        When(prioridade=Tarefa.Prioridade.BAIXA, then=Value(1)),
        default=Value(0),
        output_field=IntegerField(),
    )
    
    return queryset.annotate(peso_prioridade=peso_prioridade).order_by(
        F('data_encerramento').asc(nulls_last=True),
        '-peso_prioridade',
        'nome',
    )


def obter_resumo_do_dia(
    usuario: Usuario,
    data_referencia: Optional[ date ] = None,
) -> ResumoDoDia:
    
    fuso_local: ZoneInfo = obter_fuso_local()
    
    data_alvo: date = (
        data_referencia
        if data_referencia is not None
        else timezone.now().astimezone(fuso_local).date()
    )

    inicio_dia_utc, fim_dia_utc = converter_data_local_para_intervalo_utc(data_alvo)
    
    statuses_ativos: tuple[str, str] = (
        Tarefa.Status.PENDENTE,
        Tarefa.Status.EM_ANDAMENTO,
    )

    tarefas_atrasadas_qs: QuerySet[Tarefa] = _ordenar_tarefas_por_prazo_e_prioridade(
        Tarefa.objects.filter(
            usuario=usuario,
            status__in=statuses_ativos,
            data_encerramento__isnull=False,
            data_encerramento__lt=inicio_dia_utc,
        ).select_related('area')
    )

    eventos_do_dia_qs: QuerySet[Evento] = listar_eventos(
        usuario=usuario,
        inicio=inicio_dia_utc,
        fim=fim_dia_utc,
    )

    tarefas_do_dia_qs: QuerySet[Tarefa] = _ordenar_tarefas_por_prazo_e_prioridade(
        Tarefa.objects.filter(
            usuario=usuario,
            data_encerramento__gte=inicio_dia_utc,
            data_encerramento__lte=fim_dia_utc,
        ).select_related('area')
    )

    return {
        'data_referencia': data_alvo,
        'inicio_dia_utc': inicio_dia_utc,
        'fim_dia_utc': fim_dia_utc,
        'tarefas_atrasadas': tarefas_atrasadas_qs,
        'eventos_do_dia': eventos_do_dia_qs,
        'tarefas_do_dia': tarefas_do_dia_qs,
    }


def obter_resumo_semanal(
    usuario: Usuario,
    data_referencia: Optional[ date ] = None,
    modo: ModoResumoSemanal = 'PROXIMOS_7_DIAS',
) -> ResumoSemanal:
    
    if modo not in ('PROXIMOS_7_DIAS', 'CALENDARIO'):
        raise ValueError(f'Modo de resumo semanal inválido: "{modo}".')

    fuso_local: ZoneInfo = obter_fuso_local()
    
    data_alvo: date = (
        data_referencia
        if data_referencia is not None
        else timezone.now().astimezone(fuso_local).date()
    )

    if modo == 'PROXIMOS_7_DIAS':
        data_inicio: date = data_alvo
    
    else:
        # Semana calendário fixa de segunda-feira (weekday=0) a domingo (weekday=6)
        data_inicio = data_alvo - timedelta(days=data_alvo.weekday())

    data_fim: date = data_inicio + timedelta(days=6)
    
    inicio_semana_utc, _ = converter_data_local_para_intervalo_utc(data_inicio)
    _, fim_semana_utc = converter_data_local_para_intervalo_utc(data_fim)

    statuses_ativos: tuple[str, str] = (
        Tarefa.Status.PENDENTE,
        Tarefa.Status.EM_ANDAMENTO,
    )

    tarefas_atrasadas_qs: QuerySet[Tarefa] = _ordenar_tarefas_por_prazo_e_prioridade(
        Tarefa.objects.filter(
            usuario=usuario,
            status__in=statuses_ativos,
            data_encerramento__isnull=False,
            data_encerramento__lt=inicio_semana_utc,
        ).select_related('area')
    )

    eventos_da_semana_qs: QuerySet[Evento] = listar_eventos(
        usuario=usuario,
        inicio=inicio_semana_utc,
        fim=fim_semana_utc,
    )

    tarefas_da_semana_qs: QuerySet[Tarefa] = _ordenar_tarefas_por_prazo_e_prioridade(
        Tarefa.objects.filter(
            usuario=usuario,
            data_encerramento__gte=inicio_semana_utc,
            data_encerramento__lte=fim_semana_utc,
        ).select_related('area')
    )

    eventos_lista: list[Evento] = list(eventos_da_semana_qs)
    tarefas_lista: list[Tarefa] = list(tarefas_da_semana_qs)

    dias: list[DiaDaSemanaResumo] = []
    
    for offset in range(7):
        dia_atual: date = data_inicio + timedelta(days=offset)
        inicio_dia_utc, fim_dia_utc = converter_data_local_para_intervalo_utc(dia_atual)

        eventos_do_dia: list[Evento] = [
            ev
            for ev in eventos_lista
            if ev.data_inicio <= fim_dia_utc and ev.data_fim >= inicio_dia_utc
        ]
    
        tarefas_do_dia: list[Tarefa] = [
            tf
            for tf in tarefas_lista
            if tf.data_encerramento is not None
            and inicio_dia_utc <= tf.data_encerramento <= fim_dia_utc
        ]

        dias.append(
            {
                'data': dia_atual,
                'inicio_dia_utc': inicio_dia_utc,
                'fim_dia_utc': fim_dia_utc,
                'eventos': eventos_do_dia,
                'tarefas': tarefas_do_dia,
            }
        )

    return {
        'modo': modo,
        'data_referencia': data_alvo,
        'data_inicio': data_inicio,
        'data_fim': data_fim,
        'inicio_semana_utc': inicio_semana_utc,
        'fim_semana_utc': fim_semana_utc,
        'tarefas_atrasadas': tarefas_atrasadas_qs,
        'eventos_da_semana': eventos_da_semana_qs,
        'tarefas_da_semana': tarefas_da_semana_qs,
        'dias': dias,
    }