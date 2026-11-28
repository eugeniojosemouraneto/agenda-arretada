from django.contrib import admin

from agenda.models import Tarefa


@admin.register(Tarefa)
class TarefaAdmin(admin.ModelAdmin):
    
    list_display = (
        'nome',
        'usuario',
        'area',
        'status',
        'prioridade',
        'data_encerramento',
        'data_conclusao',
    )
    
    list_filter = (
        'status', 
        'prioridade', 
        'usuario', 
        'area', 
        'data_encerramento'
    )
    
    search_fields = (
        'nome', 
        'descricao', 
        'usuario__username', 
        'area__nome'
    )
    
    readonly_fields = ('data_cadastro', 'data_conclusao')
    
    date_hierarchy = 'data_encerramento'
    
    ordering = ('data_encerramento', '-prioridade', 'nome')