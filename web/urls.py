from django.urls import path

from web.views import (
    # Areas
    alternar_arquivo_area_view,
    criar_area_view,
    editar_area_view,
    excluir_area_view,
    lista_areas,

    # Eventos
    alterar_status_evento_view,
    criar_evento_view,
    editar_evento_view,
    excluir_evento_view,
    lista_eventos,

    # Paineis
    painel_hoje,
    painel_semanal,
)



urlpatterns = [
    # Areas
    path('areas/', lista_areas, name='lista_areas'),
    path('areas/nova/', criar_area_view, name='criar_area'),
    path('areas/<int:area_id>/editar/', editar_area_view, name='editar_area'),
    path('areas/<int:area_id>/arquivar/', alternar_arquivo_area_view, name='alternar_arquivo_area'),
    path('areas/<int:area_id>/excluir/', excluir_area_view, name='excluir_area'),

    # Eventos
    path('eventos/', lista_eventos, name='lista_eventos'),
    path('eventos/novo/', criar_evento_view, name='criar_evento'),
    path('eventos/<int:evento_id>/editar/', editar_evento_view, name='editar_evento'),
    path('eventos/<int:evento_id>/status/', alterar_status_evento_view, name='alterar_status_evento'),
    path('eventos/<int:evento_id>/excluir/', excluir_evento_view, name='excluir_evento'),

    # Paineis
    path('', painel_hoje, name='painel_hoje'),
    path('semana/', painel_semanal, name='painel_semanal'),
]