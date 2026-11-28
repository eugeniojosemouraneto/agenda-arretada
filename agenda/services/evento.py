from datetime import datetime
from typing import Optional

from django.db.models import QuerySet

from agenda.exceptions import (
    DataInvalidaError,
    PermissaoNegadaError,
    RecursoNaoEncontradoError,
    RegraNegocioError,
)
from agenda.models import (
    Area, Evento
)
from agenda.services.area import _obter_area_do_usuario

from usuarios.models import Usuario


def _validar_area_ativa_do_usuario(
    usuario: Usuario,
    area_id: Optional[ int ]
) -> Optional[ Area ]:

    if area_id is None:
        return None

    area: Area = _obter_area_do_usuario( usuario=usuario, area_id=area_id )

    if area.foi_arquivado:
        raise RegraNegocioError('Não é possível vincular um evento a uma área arquivada.')

    return area


def _obter_evento_do_usuario(
    usuario: Usuario, 
    evento_id: int
) -> Evento:
    
    evento: Optional[ Evento ] = (
        Evento.objects.select_related( 'area' ).filter( pk=evento_id ).first()
    )
    
    if evento is None:
        raise RecursoNaoEncontradoError('Evento não encontrado.')
    
    if evento.usuario_id != usuario.pk:
        raise PermissaoNegadaError('Você não tem permissão para acessar este evento.')
    
    return evento


def criar_evento(
    usuario: Usuario,
    nome: str,
    data_inicio: datetime,
    data_fim: Optional[ datetime ] = None,
    area_id: Optional[int] = None,
    descricao: str = '',
    status: str = Evento.Status.NAO_OCORREU,
    dia_inteiro: bool = False,
    local_ou_link: str = '',
) -> Evento:

    nome_limpo: str = nome.strip()

    if not nome_limpo:
        raise ValueError('O nome do evento é obrigatório.')

    data_fim_final: datetime = data_fim if data_fim is not None else data_inicio
    
    if data_fim_final < data_inicio:
        raise DataInvalidaError('A data de fim do evento não pode ser anterior à data de início.')

    area: Optional[Area] = _validar_area_ativa_do_usuario( usuario=usuario, area_id=area_id )

    novo_evento: Evento = Evento.objects.create(
        usuario=usuario,
        area=area,
        nome=nome_limpo,
        descricao=descricao.strip(),
        status=status,
        data_inicio=data_inicio,
        data_fim=data_fim_final,
        dia_inteiro=dia_inteiro,
        local_ou_link=local_ou_link.strip(),
    )
    
    return novo_evento


def listar_eventos(
    usuario: Usuario,
    area_id: Optional[ int ] = None,
    status: Optional[ str ] = None,
    inicio: Optional[ datetime ] = None,
    fim: Optional[ datetime ] = None,
) -> QuerySet[ Evento ]:
    
    queryset: QuerySet[ Evento ] = Evento.objects.filter( usuario=usuario ).select_related('area')

    if area_id is not None:
        queryset = queryset.filter( area_id=area_id )

    if status is not None:
        queryset = queryset.filter( status=status )

    if inicio is not None and fim is not None:
        # Sobreposição de período: eventos que começam antes do fim e terminam após o início da janela
        queryset = queryset.filter( data_inicio__lte=fim, data_fim__gte=inicio )
    
    elif inicio is not None:
        # A partir do início: eventos ainda em andamento ou futuros após a data de início
        queryset = queryset.filter( data_fim__gte=inicio )
    
    elif fim is not None:
        # Até o fim: eventos que já começaram ou iniciam antes do limite final
        queryset = queryset.filter( data_inicio__lte=fim )

    return queryset.order_by( 'data_inicio', 'nome' )


