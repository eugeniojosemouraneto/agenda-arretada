from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from usuarios.forms import AlterarSenhaForm, EditarPerfilForm
from usuarios.services import alterar_senha_usuario, editar_perfil_usuario


@login_required
def perfil_view(request: HttpRequest) -> HttpResponse:
    
    usuario = request.user
    
    acao = request.POST.get('acao') if request.method == 'POST' else None

    if acao == 'editar_perfil':
        form_perfil = EditarPerfilForm(request.POST)
        form_senha = AlterarSenhaForm()

        if form_perfil.is_valid():
            dados = form_perfil.cleaned_data
    
            try:
                editar_perfil_usuario(
                    usuario_id=usuario.pk,
                    first_name=dados.get('first_name', ''),
                    last_name=dados.get('last_name', ''),
                    email=dados['email'],
                    telefone=dados.get('telefone', ''),
                )
    
            except ValidationError as exc:
                for mensagem in exc.messages:
                    form_perfil.add_error(None, mensagem)
                messages.error(request, 'Não foi possível atualizar os dados do perfil.')
    
            else:
                messages.success(request, 'Dados pessoais atualizados com sucesso!')
                return redirect('perfil')
    
        else:
            messages.error(request, 'Por favor, corrija os erros no formulário de dados pessoais.')

    elif acao == 'alterar_senha':
        form_perfil = EditarPerfilForm(
            initial={
                'first_name': usuario.first_name,
                'last_name': usuario.last_name,
                'email': usuario.email,
                'telefone': usuario.telefone or '',
            }
        )
    
        form_senha = AlterarSenhaForm(request.POST)

        if form_senha.is_valid():
            dados = form_senha.cleaned_data
    
            try:
                alterar_senha_usuario(
                    usuario_id=usuario.pk,
                    senha_atual=dados['senha_atual'],
                    nova_senha=dados['nova_senha'],
                )
    
            except ValidationError as exc:
                for mensagem in exc.messages:
                    form_senha.add_error(None, mensagem)
                messages.error(request, 'Não foi possível alterar a senha.')
    
            else:
                usuario.refresh_from_db()
                # Atualiza o hash de autenticação na sessão atual para evitar que o usuário seja deslogado após trocar a senha
                update_session_auth_hash(request, usuario)
                messages.success(request, 'Senha alterada com sucesso!')
                return redirect('perfil')
    
        else:
            messages.error(request, 'Por favor, corrija os erros no formulário de alteração de senha.')

    else:
        form_perfil = EditarPerfilForm(
            initial={
                'first_name': usuario.first_name,
                'last_name': usuario.last_name,
                'email': usuario.email,
                'telefone': usuario.telefone or '',
            }
        )
    
        form_senha = AlterarSenhaForm()

    return render(
        request,
        'usuarios/perfil.html',
        {
            'form_perfil': form_perfil,
            'form_senha': form_senha,
        },
    )