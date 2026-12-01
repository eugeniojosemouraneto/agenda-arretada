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
    detalhe_evento,
    editar_evento_view,
    excluir_evento_view,
    lista_eventos,
)
from .paineis import painel_hoje, painel_semanal
from .tarefas import (
    alterar_status_tarefa_view,
    criar_tarefa_view,
    detalhe_tarefa,
    editar_tarefa_view,
    excluir_tarefa_view,
    lista_tarefas,
)

__all__ = [
    'alternar_arquivo_area_view',
    'alterar_status_evento_view',
    'alterar_status_tarefa_view',
    'criar_area_view',
    'criar_evento_view',
    'criar_tarefa_view',
    'detalhe_evento',
    'detalhe_tarefa',
    'editar_area_view',
    'editar_evento_view',
    'editar_tarefa_view',
    'excluir_area_view',
    'excluir_evento_view',
    'excluir_tarefa_view',
    'lista_areas',
    'lista_eventos',
    'lista_tarefas',
    'painel_hoje',
    'painel_semanal',
]