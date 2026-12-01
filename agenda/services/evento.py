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


def obter_evento(
    usuario: Usuario, 
    evento_id: int
) -> Evento:

    return _obter_evento_do_usuario(usuario=usuario, evento_id=evento_id)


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


def editar_evento(
    usuario: Usuario,
    evento_id: int,
    nome: Optional[ str ] = None,
    data_inicio: Optional[ datetime ] = None,
    data_fim: Optional[ datetime ] = None,
    area_id: Optional[ int ] = None,
    remover_area: bool = False,
    descricao: Optional[ str ] = None,
    status: Optional[ str ] = None,
    dia_inteiro: Optional[ bool ] = None,
    local_ou_link: Optional[ str ] = None,
) -> Evento:
    
    evento: Evento = _obter_evento_do_usuario( usuario=usuario, evento_id=evento_id )
    
    campos_atualizados: list[ str ] = []

    if nome is not None:
        nome_limpo: str = nome.strip()

        if not nome_limpo:
            raise ValueError('O nome do evento é obrigatório.')
        
        evento.nome = nome_limpo
        campos_atualizados.append('nome')

    nova_data_inicio: datetime = data_inicio if data_inicio is not None else evento.data_inicio
    
    nova_data_fim: datetime = data_fim if data_fim is not None else evento.data_fim

    if nova_data_fim < nova_data_inicio:
        raise DataInvalidaError('A data de fim do evento não pode ser anterior à data de início.')

    if data_inicio is not None:
        evento.data_inicio = nova_data_inicio
        campos_atualizados.append('data_inicio')

    if data_fim is not None:
        evento.data_fim = nova_data_fim
        campos_atualizados.append('data_fim')

    if remover_area:
        if evento.area_id is not None:
            evento.area = None
            campos_atualizados.append('area')
    
    elif area_id is not None and area_id != evento.area_id:
        nova_area: Optional[ Area ] = _validar_area_ativa_do_usuario( usuario=usuario, area_id=area_id )
        
        evento.area = nova_area
        campos_atualizados.append('area')

    if descricao is not None:
        evento.descricao = descricao.strip()
        campos_atualizados.append('descricao')

    if status is not None:
        if status not in Evento.Status.values:
            raise ValueError(f'Status de evento inválido: "{status}".')
        
        evento.status = status
        campos_atualizados.append('status')

    if dia_inteiro is not None:
        evento.dia_inteiro = dia_inteiro
        campos_atualizados.append('dia_inteiro')

    if local_ou_link is not None:
        evento.local_ou_link = local_ou_link.strip()
        campos_atualizados.append('local_ou_link')

    if campos_atualizados:
        evento.save(update_fields=campos_atualizados)

    return evento


def alterar_status_evento(
    usuario: Usuario,
    evento_id: int,
    novo_status: str,
) -> Evento:
    
    evento: Evento = _obter_evento_do_usuario( usuario=usuario, evento_id=evento_id )

    if novo_status not in Evento.Status.values:
        raise ValueError(f'Status de evento inválido: "{novo_status}".')

    if evento.status != novo_status:
        evento.status = novo_status
        evento.save(update_fields=['status'])

    return evento


def excluir_evento(
    usuario: Usuario, 
    evento_id: int
) -> None:
    
    evento: Evento = _obter_evento_do_usuario( usuario=usuario, evento_id=evento_id )
    evento.delete()