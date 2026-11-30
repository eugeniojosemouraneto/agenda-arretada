from typing import Optional

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from agenda.exceptions import (
    AreaDuplicadaError,
    PermissaoNegadaError,
    RecursoNaoEncontradoError,
    RegraNegocioError,
)
from agenda.models import Area, Evento, Tarefa
from agenda.services import (
    arquivar_area,
    criar_area,
    desarquivar_area,
    editar_area,
    excluir_area,
    listar_areas,
    sugerir_cor_area,
)

from web.forms import AreaForm


def _obter_area_usuario_ou_redirecionar(
    request: HttpRequest,
    area_id: int,
) -> Optional[Area]:
    
    area: Optional[Area] = Area.objects.filter(pk=area_id).first()
    
    if area is None:
        messages.error(request, 'Área não encontrada.')
        return None
    
    if area.usuario_id != request.user.pk:
        messages.error(request, 'Você não tem permissão para acessar esta área.')
        return None
    
    return area


@login_required
def lista_areas(request: HttpRequest) -> HttpResponse:
    
    aba_bruta: str = (request.GET.get('aba') or 'ativas').strip().lower()
    
    aba: str = 'arquivadas' if aba_bruta == 'arquivadas' else 'ativas'

    todas_areas = list(listar_areas(usuario=request.user, incluir_arquivadas=True))
    
    areas_ativas: list[Area] = [a for a in todas_areas if not a.foi_arquivado]
    
    areas_arquivadas: list[Area] = [a for a in todas_areas if a.foi_arquivado]

    areas_exibidas: list[Area] = (
        areas_arquivadas if aba == 'arquivadas' else areas_ativas
    )

    return render(
        request,
        'web/areas/lista_areas.html',
        {
            'aba': aba,
            'areas': areas_exibidas,
            'total_ativas': len(areas_ativas),
            'total_arquivadas': len(areas_arquivadas),
        },
    )


@login_required
def criar_area_view(request: HttpRequest) -> HttpResponse:
    
    cor_sugerida: str = sugerir_cor_area(usuario=request.user)

    if request.method == 'POST':
        form = AreaForm(request.POST)
        if form.is_valid():
            dados = form.cleaned_data
            try:
                criar_area(
                    usuario=request.user,
                    nome=dados['nome'],
                    descricao=dados.get('descricao', ''),
                    cor=dados.get('cor'),
                )
    
            except (AreaDuplicadaError, ValidationError, ValueError) as exc:
                mensagem: str = (
                    exc.messages[0] if isinstance(exc, ValidationError) else str(exc)
                )
                form.add_error('nome', mensagem)
                messages.error(request, 'Não foi possível criar a área.')
    
            else:
                messages.success(request, 'Área criada com sucesso!')
                return redirect('lista_areas')
        else:
            messages.error(request, 'Por favor, corrija os erros destacados no formulário.')
    
    else:
        form = AreaForm(initial={'cor': cor_sugerida})

    return render(
        request,
        'web/areas/form_area.html',
        {
            'form': form,
            'modo_edicao': False,
            'cor_sugerida': cor_sugerida,
        },
    )


@login_required
def editar_area_view(request: HttpRequest, area_id: int) -> HttpResponse:
    
    area: Optional[Area] = _obter_area_usuario_ou_redirecionar(request, area_id)
    
    if area is None:
        return redirect('lista_areas')

    if request.method == 'POST':
        form = AreaForm(request.POST)
        if form.is_valid():
            dados = form.cleaned_data
            try:
                editar_area(
                    usuario=request.user,
                    area_id=area.pk,
                    nome=dados['nome'],
                    descricao=dados.get('descricao', ''),
                    cor=dados.get('cor'),
                )
    
            except (AreaDuplicadaError, ValidationError, ValueError) as exc:
                mensagem: str = (
                    exc.messages[0] if isinstance(exc, ValidationError) else str(exc)
                )
                form.add_error('nome', mensagem)
                messages.error(request, 'Não foi possível atualizar a área.')
    
            except (PermissaoNegadaError, RecursoNaoEncontradoError) as exc:
                messages.error(request, str(exc))
                return redirect('lista_areas')
    
            else:
                messages.success(request, 'Área atualizada com sucesso!')
                return redirect('lista_areas')
    
        else:
            messages.error(request, 'Por favor, corrija os erros destacados no formulário.')
    
    else:
        form = AreaForm(
            initial={
                'nome': area.nome,
                'descricao': area.descricao,
                'cor': area.cor,
            }
        )

    return render(
        request,
        'web/areas/form_area.html',
        {
            'form': form,
            'modo_edicao': True,
            'area': area,
        },
    )


@login_required
@require_POST
def alternar_arquivo_area_view(request: HttpRequest, area_id: int) -> HttpResponse:
    
    area: Optional[Area] = _obter_area_usuario_ou_redirecionar(request, area_id)
    
    if area is None:
        return redirect('lista_areas')

    try:
        if area.foi_arquivado:
            desarquivar_area(usuario=request.user, area_id=area.pk)
            messages.success(request, f'A área "{area.nome}" foi desarquivada.')
            return redirect('/areas/?aba=arquivadas')
        else:
            arquivar_area(usuario=request.user, area_id=area.pk)
            messages.success(request, f'A área "{area.nome}" foi arquivada.')
            return redirect('lista_areas')
    
    except (PermissaoNegadaError, RecursoNaoEncontradoError, RegraNegocioError) as exc:
        messages.error(request, str(exc))
        return redirect('lista_areas')


@login_required
def excluir_area_view(request: HttpRequest, area_id: int) -> HttpResponse:
    
    area: Optional[Area] = _obter_area_usuario_ou_redirecionar(request, area_id)
    
    if area is None:
        return redirect('lista_areas')

    total_eventos: int = Evento.objects.filter(
        usuario=request.user,
        area=area,
    ).count()
    
    total_tarefas: int = Tarefa.objects.filter(
        usuario=request.user,
        area=area,
    ).count()

    if request.method == 'POST':
        modo_exclusao: str = (request.POST.get('modo_exclusao') or 'desvincular').strip().lower()
        excluir_itens: bool = modo_exclusao == 'cascata'

        try:
            nome_area: str = area.nome
            excluir_area(
                usuario=request.user,
                area_id=area.pk,
                excluir_itens=excluir_itens,
            )
        except (PermissaoNegadaError, RecursoNaoEncontradoError, RegraNegocioError) as exc:
            messages.error(request, str(exc))
        
        else:
            if excluir_itens:
                messages.success(
                    request,
                    f'Área "{nome_area}" e todos os seus itens vinculados foram excluídos.',
                )
            else:
                messages.success(
                    request,
                    f'Área "{nome_area}" excluída. Os itens vinculados foram mantidos sem área.',
                )
        return redirect('lista_areas')

    return render(
        request,
        'web/areas/confirmar_exclusao_area.html',
        {
            'area': area,
            'total_eventos': total_eventos,
            'total_tarefas': total_tarefas,
            'total_vinculados': total_eventos + total_tarefas,
        },
    )