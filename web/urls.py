from django.urls import path

from web.views import (
    # Areas
    alternar_arquivo_area_view,
    criar_area_view,
    editar_area_view,
    excluir_area_view,
    lista_areas,

    # Paineis
    painel_hoje,
    painel_semanal,
)

urlpatterns = [
    path('', painel_hoje, name='painel_hoje'),
    path('semana/', painel_semanal, name='painel_semanal'),
    path('areas/', lista_areas, name='lista_areas'),
    path('areas/nova/', criar_area_view, name='criar_area'),
    path('areas/<int:area_id>/editar/', editar_area_view, name='editar_area'),
    path('areas/<int:area_id>/arquivar/', alternar_arquivo_area_view, name='alternar_arquivo_area'),
    path('areas/<int:area_id>/excluir/', excluir_area_view, name='excluir_area'),
]