from django.contrib import admin

from agenda.models import Evento


@admin.register(Evento)
class EventoAdmin(admin.ModelAdmin):
    
    list_display = (
        'nome',
        'usuario',
        'area',
        'status',
        'data_inicio',
        'data_fim',
        'dia_inteiro',
    )
    
    list_filter = (
        'status', 
        'dia_inteiro', 
        'usuario', 
        'area', 
        'data_inicio'
    )
    
    search_fields = (
        'nome', 
        'descricao', 
        'local_ou_link', 
        'usuario__username', 
        'area__nome'
    )
    
    readonly_fields = ('data_cadastro',)
    
    date_hierarchy = 'data_inicio'
    
    ordering = ('-data_inicio', 'nome')
