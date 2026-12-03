from datetime import date, datetime, time
from typing import Optional

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.http import Http404, HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_POST

from agenda.exceptions import (
    DataInvalidaError,
    PermissaoNegadaError,
    RecursoNaoEncontradoError,
    RegraNegocioError,
)
from agenda.models import Area, Evento
from agenda.services import (
    alterar_status_evento,
    criar_evento,
    editar_evento,
    excluir_evento,
    listar_areas,
    listar_eventos,
    obter_evento,
    obter_fuso_local,
)
from web.forms import EventoForm
from web.views.utils import obter_url_retorno_segura


def _obter_evento_usuario_ou_redirecionar(
    request: HttpRequest,
    evento_id: int,
) -> Optional[Evento]:
    evento: Optional[Evento] = (
        Evento.objects.select_related('area').filter(pk=evento_id).first()
    )
    if evento is None:
        messages.error(request, 'Evento não encontrado.')
        return None
    if evento.usuario_id != request.user.pk:
        messages.error(request, 'Você não tem permissão para acessar este evento.')
        return None
    return evento


def _redirecionar_next_seguro(
    request: HttpRequest,
    fallback: str = 'lista_eventos',
) -> HttpResponse:
    return redirect(obter_url_retorno_segura(request, fallback=fallback))


def _interpretar_data_filtro(valor: Optional[str]) -> Optional[date]:
    if not valor:
        return None
    try:
        return date.fromisoformat(valor.strip())
    except ValueError:
        return None


@login_required
def lista_eventos(request: HttpRequest) -> HttpResponse:
    fuso_local = obter_fuso_local()
    hoje_local: date = timezone.localdate(timezone=fuso_local)

    mostrar_todos_periodos: bool = request.GET.get('todos') == '1'
    data_inicial_str: str = (request.GET.get('data_inicial') or '').strip()
    data_final_str: str = (request.GET.get('data_final') or '').strip()
    area_id_str: str = (request.GET.get('area') or '').strip()
    status_filtro: str = (request.GET.get('status') or '').strip().upper()

    data_inicial: Optional[date] = _interpretar_data_filtro(data_inicial_str)
    data_final: Optional[date] = _interpretar_data_filtro(data_final_str)

    if not mostrar_todos_periodos and data_inicial is None and data_final is None:
        data_inicial = hoje_local
        data_inicial_str = hoje_local.isoformat()

    inicio_utc: Optional[datetime] = (
        datetime.combine(data_inicial, time.min, tzinfo=fuso_local)
        if data_inicial is not None
        else None
    )
    fim_utc: Optional[datetime] = (
        datetime.combine(data_final, time.max, tzinfo=fuso_local)
        if data_final is not None
        else None
    )

    area_id: Optional[int] = int(area_id_str) if area_id_str.isdigit() else None
    status_valido: Optional[str] = (
        status_filtro if status_filtro in Evento.Status.values else None
    )

    eventos = listar_eventos(
        usuario=request.user,
        area_id=area_id,
        status=status_valido,
        inicio=inicio_utc,
        fim=fim_utc,
    )
    areas = listar_areas(usuario=request.user, incluir_arquivadas=True)

    return render(
        request,
        'web/eventos/lista_eventos.html',
        {
            'eventos': eventos,
            'areas': areas,
            'status_choices': Evento.Status.choices,
            'filtros': {
                'data_inicial': data_inicial_str,
                'data_final': data_final_str,
                'area': area_id,
                'status': status_valido or '',
                'todos': mostrar_todos_periodos,
            },
        },
    )


@login_required
def detalhe_evento(request: HttpRequest, pk: int) -> HttpResponse:
    try:
        evento: Evento = obter_evento(usuario=request.user, evento_id=pk)
    except RecursoNaoEncontradoError as exc:
        raise Http404(str(exc)) from exc
    except PermissaoNegadaError as exc:
        raise PermissionDenied(str(exc)) from exc

    url_voltar: str = obter_url_retorno_segura(request, fallback='lista_eventos')

    return render(
        request,
        'web/eventos/detalhe_evento.html',
        {
            'evento': evento,
            'url_voltar': url_voltar,
            'status_choices': Evento.Status.choices,
        },
    )


@login_required
def criar_evento_view(request: HttpRequest) -> HttpResponse:
    url_voltar: str = obter_url_retorno_segura(request, fallback='lista_eventos')

    if request.method == 'POST':
        form = EventoForm(request.POST, usuario=request.user)
        if form.is_valid():
            dados = form.cleaned_data
            area_selecionada: Optional[Area] = dados.get('area')
            try:
                criar_evento(
                    usuario=request.user,
                    nome=dados['nome'],
                    data_inicio=dados['data_inicio'],
                    data_fim=dados.get('data_fim'),
                    area_id=area_selecionada.pk if area_selecionada else None,
                    descricao=dados.get('descricao', ''),
                    dia_inteiro=bool(dados.get('dia_inteiro')),
                    local_ou_link=dados.get('local_ou_link', ''),
                )
            except DataInvalidaError as exc:
                form.add_error('data_fim', str(exc))
                messages.error(request, 'Não foi possível criar o evento.')
            except (RegraNegocioError, PermissaoNegadaError, ValueError) as exc:
                form.add_error(None, str(exc))
                messages.error(request, 'Não foi possível criar o evento.')
            else:
                messages.success(request, 'Evento criado com sucesso!')
                return redirect(url_voltar)
        else:
            messages.error(request, 'Por favor, corrija os erros destacados no formulário.')
    else:
        initial: dict = {}
        data_param: Optional[date] = _interpretar_data_filtro(request.GET.get('data'))
        if data_param is not None:
            fuso_local = obter_fuso_local()
            agora_local: datetime = timezone.localtime(timezone.now(), timezone=fuso_local)
            initial['data_inicio'] = datetime.combine(
                data_param,
                time(hour=agora_local.hour, minute=agora_local.minute),
                tzinfo=fuso_local,
            )

        form = EventoForm(usuario=request.user, initial=initial)

    return render(
        request,
        'web/eventos/form_evento.html',
        {
            'form': form,
            'modo_edicao': False,
            'url_voltar': url_voltar,
        },
    )


@login_required
def editar_evento_view(request: HttpRequest, evento_id: int) -> HttpResponse:
    url_voltar: str = obter_url_retorno_segura(request, fallback='lista_eventos')
    evento: Optional[Evento] = _obter_evento_usuario_ou_redirecionar(request, evento_id)
    if evento is None:
        return redirect(url_voltar)

    if request.method == 'POST':
        form = EventoForm(
            request.POST,
            usuario=request.user,
            area_atual_id=evento.area_id,
        )
        if form.is_valid():
            dados = form.cleaned_data
            area_selecionada: Optional[Area] = dados.get('area')
            status_escolhido: str = dados.get('status') or evento.status

            try:
                editar_evento(
                    usuario=request.user,
                    evento_id=evento.pk,
                    nome=dados['nome'],
                    data_inicio=dados['data_inicio'],
                    data_fim=dados.get('data_fim') or dados['data_inicio'],
                    area_id=area_selecionada.pk if area_selecionada else None,
                    remover_area=area_selecionada is None,
                    descricao=dados.get('descricao', ''),
                    status=status_escolhido,
                    dia_inteiro=bool(dados.get('dia_inteiro')),
                    local_ou_link=dados.get('local_ou_link', ''),
                )
            except DataInvalidaError as exc:
                form.add_error('data_fim', str(exc))
                messages.error(request, 'Não foi possível atualizar o evento.')
            except (RegraNegocioError, ValueError) as exc:
                form.add_error(None, str(exc))
                messages.error(request, 'Não foi possível atualizar o evento.')
            except (PermissaoNegadaError, RecursoNaoEncontradoError) as exc:
                messages.error(request, str(exc))
                return redirect(url_voltar)
            else:
                messages.success(request, 'Evento atualizado com sucesso!')
                return redirect(url_voltar)
        else:
            messages.error(request, 'Por favor, corrija os erros destacados no formulário.')
    else:
        fuso_local = obter_fuso_local()
        inicio_local = timezone.localtime(evento.data_inicio, timezone=fuso_local)
        fim_local = (
            timezone.localtime(evento.data_fim, timezone=fuso_local)
            if evento.data_fim
            else None
        )
        form = EventoForm(
            usuario=request.user,
            area_atual_id=evento.area_id,
            initial={
                'nome': evento.nome,
                'area': evento.area_id,
                'data_inicio': inicio_local,
                'data_fim': fim_local,
                'dia_inteiro': evento.dia_inteiro,
                'local_ou_link': evento.local_ou_link,
                'descricao': evento.descricao,
                'status': evento.status,
            },
        )

    return render(
        request,
        'web/eventos/form_evento.html',
        {
            'form': form,
            'modo_edicao': True,
            'evento': evento,
            'url_voltar': url_voltar,
        },
    )


@login_required
@require_POST
def alterar_status_evento_view(request: HttpRequest, evento_id: int) -> HttpResponse:
    novo_status: str = (request.POST.get('status') or '').strip().upper()
    try:
        evento = alterar_status_evento(
            usuario=request.user,
            evento_id=evento_id,
            novo_status=novo_status,
        )
    except (PermissaoNegadaError, RecursoNaoEncontradoError, ValueError) as exc:
        messages.error(request, str(exc))
    else:
        messages.success(
            request,
            f'Status do evento "{evento.nome}" alterado para {evento.get_status_display()}.',
        )

    return _redirecionar_next_seguro(request, fallback='lista_eventos')


@login_required
@require_POST
def excluir_evento_view(request: HttpRequest, evento_id: int) -> HttpResponse:
    evento: Optional[Evento] = _obter_evento_usuario_ou_redirecionar(request, evento_id)
    if evento is None:
        return _redirecionar_next_seguro(request, fallback='lista_eventos')

    nome_evento: str = evento.nome
    try:
        excluir_evento(usuario=request.user, evento_id=evento.pk)
    except (PermissaoNegadaError, RecursoNaoEncontradoError) as exc:
        messages.error(request, str(exc))
    else:
        messages.success(request, f'Evento "{nome_evento}" excluído com sucesso.')

    return _redirecionar_next_seguro(request, fallback='lista_eventos')