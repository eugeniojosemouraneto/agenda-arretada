from datetime import date, timedelta
from typing import Optional, TypedDict

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone

from agenda.services import (
    ModoResumoSemanal,
    obter_fuso_local,
    obter_resumo_do_dia,
    obter_resumo_semanal,
)

DIAS_SEMANA_CURTOS: tuple[str, ...] = (
    'Seg',
    'Ter',
    'Qua',
    'Qui',
    'Sex',
    'Sáb',
    'Dom',
)


class ItemDiaSemana(TypedDict):
    data: date
    iso: str
    dia_curto: str
    numero_dia: int
    ativo: bool
    eh_hoje: bool
    url: str


def _interpretar_data_parametro(valor: Optional[str]) -> Optional[date]:
    
    if not valor:
        return None
    
    try:
        return date.fromisoformat(valor.strip())
    
    except ValueError:
        return None


def _montar_faixa_semanal(data_selecionada: date, hoje_local: date) -> list[ItemDiaSemana]:
    
    segunda_feira: date = data_selecionada - timedelta(days=data_selecionada.weekday())
    
    url_base: str = reverse('painel_hoje')
    
    dias: list[ItemDiaSemana] = []

    for offset in range(7):
        dia_item: date = segunda_feira + timedelta(days=offset)
        iso_item: str = dia_item.isoformat()
        dias.append(
            {
                'data': dia_item,
                'iso': iso_item,
                'dia_curto': DIAS_SEMANA_CURTOS[offset],
                'numero_dia': dia_item.day,
                'ativo': dia_item == data_selecionada,
                'eh_hoje': dia_item == hoje_local,
                'url': f'{url_base}?data={iso_item}',
            }
        )

    return dias


@login_required
def painel_hoje(request: HttpRequest) -> HttpResponse:
    
    data_referencia: Optional[date] = _interpretar_data_parametro(
        request.GET.get('data')
    )
    
    resumo = obter_resumo_do_dia(
        usuario=request.user,
        data_referencia=data_referencia,
    )
    
    data_atual: date = resumo['data_referencia']
    
    hoje_local: date = timezone.now().astimezone(obter_fuso_local()).date()

    return render(
        request,
        'web/painel_hoje.html',
        {
            'resumo': resumo,
            'eh_hoje': data_atual == hoje_local,
            'dias_semana': _montar_faixa_semanal(data_atual, hoje_local),
            'data_anterior': (data_atual - timedelta(days=1)).isoformat(),
            'data_seguinte': (data_atual + timedelta(days=1)).isoformat(),
        },
    )


@login_required
def painel_semanal(request: HttpRequest) -> HttpResponse:
    
    data_referencia: Optional[date] = _interpretar_data_parametro(
        request.GET.get('data')
    )
    
    modo_bruto: str = (request.GET.get('modo') or 'PROXIMOS_7_DIAS').strip().upper()
    
    modo: ModoResumoSemanal = (
        'CALENDARIO' if modo_bruto == 'CALENDARIO' else 'PROXIMOS_7_DIAS'
    )

    resumo = obter_resumo_semanal(
        usuario=request.user,
        data_referencia=data_referencia,
        modo=modo,
    )
    
    data_atual: date = resumo['data_referencia']

    return render(
        request,
        'web/painel_semanal.html',
        {
            'resumo': resumo,
            'semana_anterior': (data_atual - timedelta(days=7)).isoformat(),
            'semana_seguinte': (data_atual + timedelta(days=7)).isoformat(),
        },
    )