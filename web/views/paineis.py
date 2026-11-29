from datetime import date, timedelta
from typing import Optional

from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import render

from agenda.services import (
    ModoResumoSemanal,
    obter_resumo_do_dia,
    obter_resumo_semanal,
)


def _interpretar_data_parametro(valor: Optional[str]) -> Optional[date]:
    
    if not valor:
        return None
    
    try:
        return date.fromisoformat(valor.strip())
    
    except ValueError:
        return None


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

    return render(
        request,
        'web/painel_hoje.html',
        {
            'resumo': resumo,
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