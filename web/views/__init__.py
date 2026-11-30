from .areas import (
    alternar_arquivo_area_view,
    criar_area_view,
    editar_area_view,
    excluir_area_view,
    lista_areas,
)

from .eventos import (
    alterar_status_evento_view,
    criar_evento_view,
    editar_evento_view,
    excluir_evento_view,
    lista_eventos,
)

from .paineis import (
    painel_hoje, 
    painel_semanal
)


__all__ = [
    # Areas
    'alternar_arquivo_area_view',
    'criar_area_view',
    'editar_area_view',
    'excluir_area_view',
    'lista_areas',

    # Eventos
    'alterar_status_evento_view',
    'criar_evento_view',
    'editar_evento_view',
    'excluir_evento_view',
    'lista_eventos',

    # Paineis
    'painel_hoje',
    'painel_semanal',
]