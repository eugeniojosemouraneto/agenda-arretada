from django.urls import path

from web.views import painel_hoje, painel_semanal

urlpatterns = [
    path('', painel_hoje, name='painel_hoje'),
    path('semana/', painel_semanal, name='painel_semanal'),
]