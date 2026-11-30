from .areas import (
    alternar_arquivo_area_view,
    criar_area_view,
    editar_area_view,
    excluir_area_view,
    lista_areas,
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

    # Paineis
    'painel_hoje',
    'painel_semanal',
]