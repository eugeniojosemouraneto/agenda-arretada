from datetime import datetime
from typing import Optional

from django.db.models import (
    Case, 
    F, 
    IntegerField, 
    QuerySet, 
    Value, 
    When
)
from django.utils import timezone

from agenda.exceptions import (
    PermissaoNegadaError,
    RecursoNaoEncontradoError,
    RegraNegocioError,
)
from agenda.models import Area, Tarefa
from agenda.services.area import _obter_area_do_usuario

from usuarios.models import Usuario


def _validar_area_ativa_do_usuario(
    usuario: Usuario,
    area_id: Optional[ int ],
) -> Optional[ Area ]:
    
    if area_id is None:
        return None

    area: Area = _obter_area_do_usuario( usuario=usuario, area_id=area_id )
    
    if area.foi_arquivado:
        raise RegraNegocioError('Não é possível vincular uma tarefa a uma área arquivada.')
    
    return area


def _obter_tarefa_do_usuario(
    usuario: Usuario, 
    tarefa_id: int
) -> Tarefa:

    tarefa: Optional[ Tarefa ] = (
        Tarefa.objects.select_related('area').filter( pk=tarefa_id ).first()
    )

    if tarefa is None:
        raise RecursoNaoEncontradoError('Tarefa não encontrada.')

    if tarefa.usuario_id != usuario.pk:
        raise PermissaoNegadaError('Você não tem permissão para acessar esta tarefa.')

    return tarefa


def obter_tarefa(
    usuario: Usuario, 
    tarefa_id: int
) -> Tarefa:

    return _obter_tarefa_do_usuario(usuario=usuario, tarefa_id=tarefa_id)


def criar_tarefa(
    usuario: Usuario,
    nome: str,
    area_id: Optional[ int ] = None,
    descricao: str = '',
    status: str = Tarefa.Status.PENDENTE,
    prioridade: str = Tarefa.Prioridade.MEDIA,
    data_encerramento: Optional[ datetime ] = None,
) -> Tarefa:
    
    nome_limpo: str = nome.strip()
    
    if not nome_limpo:
        raise ValueError('O nome da tarefa é obrigatório.')

    if status not in Tarefa.Status.values:
        raise ValueError(f'Status de tarefa inválido: "{status}".')

    if prioridade not in Tarefa.Prioridade.values:
        raise ValueError(f'Prioridade de tarefa inválida: "{prioridade}".')

    area: Optional[ Area ] = _validar_area_ativa_do_usuario( usuario=usuario, area_id=area_id )

    data_conclusao: Optional[ datetime ] = (
        timezone.now() if status == Tarefa.Status.CONCLUIDA else None
    )

    nova_tarefa: Tarefa = Tarefa.objects.create(
        usuario=usuario,
        area=area,
        nome=nome_limpo,
        descricao=descricao.strip(),
        status=status,
        prioridade=prioridade,
        data_encerramento=data_encerramento,
        data_conclusao=data_conclusao,
    )

    return nova_tarefa


def listar_tarefas(
    usuario: Usuario,
    area_id: Optional[ int ] = None,
    status: Optional[ str ] = None,
    apenas_ativas: bool = False,
    atrasadas: bool = False,
    sem_prazo: bool = False,
) -> QuerySet[ Tarefa ]:
    
    queryset: QuerySet[ Tarefa ] = Tarefa.objects.filter( usuario=usuario ).select_related('area')
    
    statuses_ativos: tuple[str, str] = (
        Tarefa.Status.PENDENTE,
        Tarefa.Status.EM_ANDAMENTO,
    )

    if area_id is not None:
        queryset = queryset.filter(area_id=area_id)

    if status is not None:
        queryset = queryset.filter(status=status)

    if apenas_ativas:
        queryset = queryset.filter(status__in=statuses_ativos)

    if atrasadas:
        queryset = queryset.filter(
            status__in=statuses_ativos,
            data_encerramento__isnull=False,
            data_encerramento__lt=timezone.now(),
        )

    if sem_prazo:
        queryset = queryset.filter(data_encerramento__isnull=True)

    # Converte as prioridades de texto para peso numérico para permitir ordenação por urgência real
    peso_prioridade: Case = Case(
        When(prioridade=Tarefa.Prioridade.ALTA, then=Value(3)),
        When(prioridade=Tarefa.Prioridade.MEDIA, then=Value(2)),
        When(prioridade=Tarefa.Prioridade.BAIXA, then=Value(1)),
        default=Value(0),
        output_field=IntegerField(),
    )

    # Ordena por prazo mais próximo (sem prazo no final), maior prioridade e nome
    return queryset.annotate(peso_prioridade=peso_prioridade).order_by(
        F('data_encerramento').asc(nulls_last=True),
        '-peso_prioridade',
        'nome',
    )


def editar_tarefa(
    usuario: Usuario,
    tarefa_id: int,
    nome: Optional[ str ] = None,
    area_id: Optional[ int ] = None,
    remover_area: bool = False,
    descricao: Optional[ str ] = None,
    status: Optional[ str ] = None,
    prioridade: Optional[ str ] = None,
    data_encerramento: Optional[ datetime ] = None,
    remover_prazo: bool = False,
) -> Tarefa:
    
    tarefa: Tarefa = _obter_tarefa_do_usuario(usuario=usuario, tarefa_id=tarefa_id)
    
    campos_atualizados: list[ str ] = []

    if nome is not None:
        nome_limpo: str = nome.strip()
        
        if not nome_limpo:
            raise ValueError('O nome da tarefa é obrigatório.')
        
        tarefa.nome = nome_limpo
        campos_atualizados.append('nome')

    if remover_area:
        if tarefa.area_id is not None:
            tarefa.area = None
            campos_atualizados.append('area')
    
    elif area_id is not None and area_id != tarefa.area_id:
        nova_area: Optional[ Area ] = _validar_area_ativa_do_usuario( usuario=usuario, area_id=area_id)
        
        tarefa.area = nova_area
        campos_atualizados.append('area')

    if descricao is not None:
        tarefa.descricao = descricao.strip()
        campos_atualizados.append('descricao')

    if status is not None:
        if status not in Tarefa.Status.values:
            raise ValueError(f'Status de tarefa inválido: "{status}".')

        if status != tarefa.status:
            tarefa.status = status
            campos_atualizados.append('status')

            if status == Tarefa.Status.CONCLUIDA:
                tarefa.data_conclusao = timezone.now()
                campos_atualizados.append('data_conclusao')
        
            elif tarefa.data_conclusao is not None:
                tarefa.data_conclusao = None
                campos_atualizados.append('data_conclusao')

    if prioridade is not None:
        if prioridade not in Tarefa.Prioridade.values:
            raise ValueError(f'Prioridade de tarefa inválida: "{prioridade}".')
        
        tarefa.prioridade = prioridade
        campos_atualizados.append('prioridade')

    if remover_prazo:
        if tarefa.data_encerramento is not None:
            tarefa.data_encerramento = None
            campos_atualizados.append('data_encerramento')
    
    elif data_encerramento is not None:
        tarefa.data_encerramento = data_encerramento
        campos_atualizados.append('data_encerramento')

    if campos_atualizados:
        tarefa.save(update_fields=campos_atualizados)

    return tarefa


def alterar_status_tarefa(
    usuario: Usuario,
    tarefa_id: int,
    novo_status: str,
) -> Tarefa:
    
    tarefa: Tarefa = _obter_tarefa_do_usuario( usuario=usuario, tarefa_id=tarefa_id)

    if novo_status not in Tarefa.Status.values:
        raise ValueError(f'Status de tarefa inválido: "{novo_status}".')

    if tarefa.status == novo_status:
        return tarefa

    tarefa.status = novo_status
    campos_atualizados: list[str] = ['status']

    if novo_status == Tarefa.Status.CONCLUIDA:
        if tarefa.data_conclusao is None:
            tarefa.data_conclusao = timezone.now()
            campos_atualizados.append('data_conclusao')

    elif tarefa.data_conclusao is not None:
        tarefa.data_conclusao = None
        campos_atualizados.append('data_conclusao')

    tarefa.save(update_fields=campos_atualizados)

    return tarefa


def excluir_tarefa(
    usuario: Usuario, 
    tarefa_id: int
) -> None:

    tarefa: Tarefa = _obter_tarefa_do_usuario( usuario=usuario, tarefa_id=tarefa_id )
    tarefa.delete()