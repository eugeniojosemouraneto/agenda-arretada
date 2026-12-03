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
    PermissaoNegadaError,
    RecursoNaoEncontradoError,
    RegraNegocioError,
)
from agenda.models import Area, Tarefa
from agenda.services import (
    alterar_status_tarefa,
    criar_tarefa,
    editar_tarefa,
    excluir_tarefa,
    listar_areas,
    listar_tarefas,
    obter_fuso_local,
    obter_tarefa,
)
from web.forms import TarefaForm
from web.views.utils import obter_url_retorno_segura


def _obter_tarefa_usuario_ou_redirecionar(
    request: HttpRequest,
    tarefa_id: int,
) -> Optional[Tarefa]:
    tarefa: Optional[Tarefa] = (
        Tarefa.objects.select_related('area').filter(pk=tarefa_id).first()
    )
    if tarefa is None:
        messages.error(request, 'Tarefa não encontrada.')
        return None
    if tarefa.usuario_id != request.user.pk:
        messages.error(request, 'Você não tem permissão para acessar esta tarefa.')
        return None
    return tarefa


def _redirecionar_next_seguro(
    request: HttpRequest,
    fallback: str = 'lista_tarefas',
) -> HttpResponse:
    return redirect(obter_url_retorno_segura(request, fallback=fallback))


def _interpretar_data_param(valor: Optional[str]) -> Optional[date]:
    if not valor:
        return None
    try:
        return date.fromisoformat(valor.strip())
    except ValueError:
        return None


@login_required
def lista_tarefas(request: HttpRequest) -> HttpResponse:
    aba_bruta: str = (request.GET.get('aba') or 'ativas').strip().lower()
    abas_validas = {'ativas', 'concluidas', 'nao_concluidas', 'todas'}
    aba: str = aba_bruta if aba_bruta in abas_validas else 'ativas'

    area_id_str: str = (request.GET.get('area') or '').strip()
    prioridade_filtro: str = (request.GET.get('prioridade') or '').strip().upper()
    apenas_atrasadas: bool = request.GET.get('atrasadas') == '1'
    apenas_sem_prazo: bool = request.GET.get('sem_prazo') == '1'

    area_id: Optional[int] = int(area_id_str) if area_id_str.isdigit() else None
    prioridade_valida: Optional[str] = (
        prioridade_filtro if prioridade_filtro in Tarefa.Prioridade.values else None
    )

    apenas_ativas = False
    status_filtro: Optional[str] = None
    if aba == 'ativas':
        apenas_ativas = True
    elif aba == 'concluidas':
        status_filtro = Tarefa.Status.CONCLUIDA
    elif aba == 'nao_concluidas':
        status_filtro = Tarefa.Status.NAO_CONCLUIDA

    tarefas_qs = listar_tarefas(
        usuario=request.user,
        area_id=area_id,
        status=status_filtro,
        apenas_ativas=apenas_ativas,
        atrasadas=apenas_atrasadas,
        sem_prazo=apenas_sem_prazo,
    )
    if prioridade_valida is not None:
        tarefas_qs = tarefas_qs.filter(prioridade=prioridade_valida)

    areas = listar_areas(usuario=request.user, incluir_arquivadas=True)

    return render(
        request,
        'web/tarefas/lista_tarefas.html',
        {
            'tarefas': tarefas_qs,
            'areas': areas,
            'aba': aba,
            'agora': timezone.now(),
            'prioridade_choices': Tarefa.Prioridade.choices,
            'filtros': {
                'area': area_id,
                'prioridade': prioridade_valida or '',
                'atrasadas': apenas_atrasadas,
                'sem_prazo': apenas_sem_prazo,
            },
        },
    )


@login_required
def detalhe_tarefa(request: HttpRequest, pk: int) -> HttpResponse:
    try:
        tarefa: Tarefa = obter_tarefa(usuario=request.user, tarefa_id=pk)
    except RecursoNaoEncontradoError as exc:
        raise Http404(str(exc)) from exc
    except PermissaoNegadaError as exc:
        raise PermissionDenied(str(exc)) from exc

    url_voltar: str = obter_url_retorno_segura(request, fallback='lista_tarefas')

    return render(
        request,
        'web/tarefas/detalhe_tarefa.html',
        {
            'tarefa': tarefa,
            'agora': timezone.now(),
            'url_voltar': url_voltar,
            'status_choices': Tarefa.Status.choices,
        },
    )


@login_required
def criar_tarefa_view(request: HttpRequest) -> HttpResponse:
    url_voltar: str = obter_url_retorno_segura(request, fallback='lista_tarefas')

    if request.method == 'POST':
        form = TarefaForm(request.POST, usuario=request.user)
        if form.is_valid():
            dados = form.cleaned_data
            area_selecionada: Optional[Area] = dados.get('area')
            try:
                criar_tarefa(
                    usuario=request.user,
                    nome=dados['nome'],
                    area_id=area_selecionada.pk if area_selecionada else None,
                    descricao=dados.get('descricao', ''),
                    prioridade=dados.get('prioridade') or Tarefa.Prioridade.MEDIA,
                    data_encerramento=dados.get('data_encerramento'),
                )
            except (RegraNegocioError, PermissaoNegadaError, ValueError) as exc:
                form.add_error(None, str(exc))
                messages.error(request, 'Não foi possível criar a tarefa.')
            else:
                messages.success(request, 'Tarefa criada com sucesso!')
                return redirect(url_voltar)
        else:
            messages.error(request, 'Por favor, corrija os erros destacados no formulário.')
    else:
        initial: dict = {}
        data_param: Optional[date] = _interpretar_data_param(request.GET.get('data'))
        if data_param is not None:
            fuso_local = obter_fuso_local()
            initial['data_encerramento'] = datetime.combine(
                data_param,
                time(hour=23, minute=59),
                tzinfo=fuso_local,
            )

        form = TarefaForm(usuario=request.user, initial=initial)

    return render(
        request,
        'web/tarefas/form_tarefa.html',
        {
            'form': form,
            'modo_edicao': False,
            'url_voltar': url_voltar,
        },
    )


@login_required
def editar_tarefa_view(request: HttpRequest, tarefa_id: int) -> HttpResponse:
    url_voltar: str = obter_url_retorno_segura(request, fallback='lista_tarefas')
    tarefa: Optional[Tarefa] = _obter_tarefa_usuario_ou_redirecionar(request, tarefa_id)
    if tarefa is None:
        return redirect(url_voltar)

    if request.method == 'POST':
        form = TarefaForm(
            request.POST,
            usuario=request.user,
            area_atual_id=tarefa.area_id,
        )
        if form.is_valid():
            dados = form.cleaned_data
            area_selecionada: Optional[Area] = dados.get('area')
            prazo_informado = dados.get('data_encerramento')
            status_escolhido: str = dados.get('status') or tarefa.status

            try:
                editar_tarefa(
                    usuario=request.user,
                    tarefa_id=tarefa.pk,
                    nome=dados['nome'],
                    area_id=area_selecionada.pk if area_selecionada else None,
                    remover_area=area_selecionada is None,
                    descricao=dados.get('descricao', ''),
                    status=status_escolhido,
                    prioridade=dados.get('prioridade'),
                    data_encerramento=prazo_informado,
                    remover_prazo=prazo_informado is None,
                )
            except (RegraNegocioError, ValueError) as exc:
                form.add_error(None, str(exc))
                messages.error(request, 'Não foi possível atualizar a tarefa.')
            except (PermissaoNegadaError, RecursoNaoEncontradoError) as exc:
                messages.error(request, str(exc))
                return redirect(url_voltar)
            else:
                messages.success(request, 'Tarefa atualizada com sucesso!')
                return redirect(url_voltar)
        else:
            messages.error(request, 'Por favor, corrija os erros destacados no formulário.')
    else:
        fuso_local = obter_fuso_local()
        prazo_local = (
            timezone.localtime(tarefa.data_encerramento, timezone=fuso_local)
            if tarefa.data_encerramento
            else None
        )
        form = TarefaForm(
            usuario=request.user,
            area_atual_id=tarefa.area_id,
            initial={
                'nome': tarefa.nome,
                'area': tarefa.area_id,
                'prioridade': tarefa.prioridade,
                'data_encerramento': prazo_local,
                'status': tarefa.status,
                'descricao': tarefa.descricao,
            },
        )

    return render(
        request,
        'web/tarefas/form_tarefa.html',
        {
            'form': form,
            'modo_edicao': True,
            'tarefa': tarefa,
            'url_voltar': url_voltar,
        },
    )


@login_required
@require_POST
def alterar_status_tarefa_view(request: HttpRequest, tarefa_id: int) -> HttpResponse:
    novo_status: str = (request.POST.get('status') or '').strip().upper()
    try:
        tarefa = alterar_status_tarefa(
            usuario=request.user,
            tarefa_id=tarefa_id,
            novo_status=novo_status,
        )
    except (PermissaoNegadaError, RecursoNaoEncontradoError, ValueError) as exc:
        messages.error(request, str(exc))
    else:
        messages.success(
            request,
            f'Status da tarefa "{tarefa.nome}" alterado para {tarefa.get_status_display()}.',
        )

    return _redirecionar_next_seguro(request, fallback='lista_tarefas')


@login_required
@require_POST
def excluir_tarefa_view(request: HttpRequest, tarefa_id: int) -> HttpResponse:
    tarefa: Optional[Tarefa] = _obter_tarefa_usuario_ou_redirecionar(request, tarefa_id)
    if tarefa is None:
        return _redirecionar_next_seguro(request, fallback='lista_tarefas')

    nome_tarefa: str = tarefa.nome
    try:
        excluir_tarefa(usuario=request.user, tarefa_id=tarefa.pk)
    except (PermissaoNegadaError, RecursoNaoEncontradoError) as exc:
        messages.error(request, str(exc))
    else:
        messages.success(request, f'Tarefa "{nome_tarefa}" excluída com sucesso.')

    return _redirecionar_next_seguro(request, fallback='lista_tarefas')