from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from usuarios.models import Usuario


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    list_display = ('username', 'email', 'first_name', 'last_name', 'telefone', 'is_staff')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'telefone')

    fieldsets = UserAdmin.fieldsets + (
        ('Informações Adicionais', {'fields': ('telefone',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Informações Adicionais', {'fields': ('email', 'telefone')}),
    )