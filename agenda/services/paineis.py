from datetime import (
    date, 
    datetime, 
    time, 
    timezone as dt_timezone
)
from typing import Optional, TypedDict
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


class ResumoDoDia(TypedDict):
    data_referencia: date
    inicio_dia_utc: datetime
    fim_dia_utc: datetime
    tarefas_atrasadas: QuerySet[ Tarefa ]
    eventos_do_dia: QuerySet[ Evento ]
    tarefas_do_dia: QuerySet[ Tarefa ]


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