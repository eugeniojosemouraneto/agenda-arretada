from .area import (
    PALETA_CORES_AREA,
    arquivar_area,
    criar_area,
    desarquivar_area,
    editar_area,
    excluir_area,
    listar_areas,
    sugerir_cor_area,
)

from .evento import (
    criar_evento, 
    listar_eventos,
    editar_evento,
    alterar_status_evento, 
    excluir_evento, 
)

from .tarefa import (
    criar_tarefa,
    listar_tarefas,
    editar_tarefa,
    alterar_status_tarefa,
    excluir_tarefa,
)


__all__ = [
    # Área
    'PALETA_CORES_AREA',
    'sugerir_cor_area',
    'criar_area',
    'editar_area',
    'listar_areas',
    'arquivar_area',
    'desarquivar_area',
    'excluir_area',
    
    # Evento
    'criar_evento',
    'listar_eventos',
    'editar_evento',
    'alterar_status_evento', 
    'excluir_evento', 

    # Tarefa
    'criar_tarefa',
    'listar_tarefas',
    'editar_tarefa',
    'alterar_status_tarefa',
    'excluir_tarefa'
]