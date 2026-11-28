from django.contrib import admin

from agenda.models import Area


@admin.register(Area)
class AreaAdmin(admin.ModelAdmin):
    
    list_display = (
        'nome',
        'usuario',
        'cor',
        'foi_arquivado',
        'data_cadastro',
        'data_arquivamento',
    )
    
    list_filter = (
        'foi_arquivado', 
        'usuario', 
        'data_cadastro'
    )
    
    search_fields = (
        'nome', 
        'descricao', 
        'usuario__username', 
        'usuario__email'
    )
    
    readonly_fields = ('data_cadastro', 'data_arquivamento')
    
    ordering = ('usuario', 'nome')