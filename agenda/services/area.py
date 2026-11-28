"""Casos de uso e funções auxiliares do domínio Área."""

from typing import Optional

from django.db import transaction
from django.db.models import QuerySet
from django.utils import timezone

from agenda.exceptions import (
    AreaDuplicadaError,
    PermissaoNegadaError,
    RecursoNaoEncontradoError,
)
from agenda.models import (
    Area, 
    Evento, 
    Tarefa
)

from usuarios.models import Usuario


PALETA_CORES_AREA: tuple[ str, ... ] = (
    '#3B82F6',  # Azul
    '#10B981',  # Verde Esmeralda
    '#F59E0B',  # Ambar
    '#EF4444',  # Vermelho
    '#8B5CF6',  # Roxo
    '#EC4899',  # Rosa
    '#14B8A6',  # Turquesa
    '#F97316',  # Laranja
    '#6366F1',  # Indigo
    '#84CC16',  # Lima
    '#06B6D4',  # Ciano
    '#A855F7',  # Violeta
    '#2563EB',  # Azul Royal
    '#059669',  # Verde Floresta
    '#D97706',  # Ocre
    '#DC2626',  # Carmesim
    '#7C3AED',  # Ametista
    '#DB2777',  # Magenta
    '#0D9488',  # Verde Petroleo
    '#EA580C',  # Terracota
    '#4F46E5',  # Azul Cobalto
    '#65A30D',  # Verde Oliva
    '#0284C7',  # Azul Ceruleo
    '#9333EA',  # Orquidea
)


def _obter_area_do_usuario(
    usuario: Usuario,
    area_id: int
) -> Area:

    area: Optional[ Area ] = Area.objects.filter( pk=area_id ).first()

    if area is None:
        raise RecursoNaoEncontradoError('Área não encontrada.')

    if area.usuario_id != usuario.pk:
        raise PermissaoNegadaError('Você não tem permissão para acessar esta área.')

    return area


def sugerir_cor_area( usuario: Usuario ) -> str:
    cores_em_uso: set[ str ] = {
        
        cor.upper()

        for cor in Area.objects.filter(
            usuario=usuario,
            foi_arquivado=False,
        ).values_list( 'cor', flat=True )
        
        if cor
    }

    for cor in PALETA_CORES_AREA:
        if cor.upper() not in cores_em_uso:
            return cor

    indice_ciclico: int = len( cores_em_uso ) % len( PALETA_CORES_AREA )
    
    return PALETA_CORES_AREA[ indice_ciclico ]


def criar_area(
    usuario: Usuario,
    nome: str,
    descricao: str = '',
    cor: Optional[ str ] = None,
) -> Area:

    nome_limpo: str = nome.strip()

    if not nome_limpo:
        raise ValueError('O nome da área é obrigatório.')

    existe_duplicada: bool = Area.objects.filter(
        usuario=usuario,
        nome__iexact=nome_limpo,
    ).exists()

    if existe_duplicada:
        raise AreaDuplicadaError(f'Já existe uma área chamada "{nome_limpo}".')

    cor_limpa: str = cor.strip() if cor else ''
    cor_final: str = cor_limpa if cor_limpa else sugerir_cor_area( usuario )

    nova_area: Area = Area.objects.create(
        usuario=usuario,
        nome=nome_limpo,
        descricao=descricao.strip(),
        cor=cor_final,
    )

    return nova_area


def listar_areas(
    usuario: Usuario,
    incluir_arquivadas: bool = False,
) -> QuerySet[ Area ]:

    queryset: QuerySet[ Area ] = Area.objects.filter( usuario=usuario )

    if not incluir_arquivadas:
        queryset = queryset.filter( foi_arquivado=False )

    return queryset.order_by('nome')


def editar_area(
    usuario: Usuario,
    area_id: int,
    nome: Optional[ str ] = None,
    descricao: Optional[ str ] = None,
    cor: Optional[ str ] = None, 
) -> Area:

    area: Area = _obter_area_do_usuario( usuario=usuario, area_id=area_id )

    campos_atualizados: list[ str ] = []

    if nome is not None:
        nome_limpo: str = nome.strip()

        if not nome_limpo:
            raise ValueError('O nome da área é obrigatório.')

        existe_conflito: bool = (
            Area.objects.filter( usuario=usuario, nome__iexact=nome_limpo )
            .exclude( pk=area.pk )
            .exists()
        )

        if existe_conflito:
            raise AreaDuplicadaError(f'Já existe uma área chamado "{nome_limpo}".')

        area.nome = nome_limpo
        campos_atualizados.append('nome')

    if descricao is not None:
        area.descricao = descricao.strip()
        campos_atualizados.append('descricao')

    if cor is not None:
        cor_limpa: str = cor.strip()
        
        if not cor_limpa:
            raise ValueError('A cor da área não pode ser vazia.')

        area.cor = cor_limpa
        campos_atualizados.append('cor')

    if campos_atualizados:
        area.save( update_fields=campos_atualizados )

    return area


def arquivar_area(
    usuario: Usuario,
    area_id: int
) -> Area:

    area: Area = _obter_area_do_usuario( usuario=usuario, area_id=area_id )

    if not area.foi_arquivado:
        area.foi_arquivado = True
        area.data_arquivamento = timezone.now()

        area.save( update_fields=['foi_arquivado', 'data_arquivamento'] )

    return area


def desarquivar_area(
    usuario: Usuario, 
    area_id: int
) -> Area:

    area: Area = _obter_area_do_usuario( usuario=usuario, area_id=area_id )

    if area.foi_arquivado:
        area.foi_arquivado = False
        area.data_arquivamento = None

        area.save(update_fields=['foi_arquivado', 'data_arquivamento'])

    return area


@transaction.atomic
def excluir_area(
    usuario: Usuario,
    area_id: int,
    excluir_itens: bool = False,
) -> None:

    area: Area = _obter_area_do_usuario( usuario=usuario, area_id=area_id )

    eventos_vinculados: QuerySet[ Evento ] = Evento.objects.filter(
        usuario=usuario,
        area=area
    )

    tarefas_vinculadas: QuerySet[ Tarefa ] = Tarefa.objects.filter(
        usuario=usuario,
        area=area
    )

    if excluir_itens:
        eventos_vinculados.delete()
        tarefas_vinculadas.delete()
    
    else:
        eventos_vinculados.update(area=None)
        tarefas_vinculadas.update(area=None)

    area.delete()