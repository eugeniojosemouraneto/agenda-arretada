from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.core.exceptions import ValidationError
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from usuarios.forms import CadastroUsuarioForm
from usuarios.services import criar_usuario


def cadastro_view(request: HttpRequest) -> HttpResponse:
    
    if request.user.is_authenticated:
        return redirect(settings.LOGIN_REDIRECT_URL)

    if request.method == 'POST':
        form = CadastroUsuarioForm(request.POST)
    
        if form.is_valid():
            dados = form.cleaned_data
    
            try:
                usuario = criar_usuario(
                    username=dados['username'],
                    email=dados['email'],
                    password=dados['password'],
                    first_name=dados.get('first_name', ''),
                    last_name=dados.get('last_name', ''),
                    telefone=dados.get('telefone') or None,
                )
    
            except ValidationError as exc:
                for mensagem in exc.messages:
                    form.add_error(None, mensagem)
                messages.error(request, 'Não foi possível concluir o cadastro. Verifique os erros abaixo.')
    
            else:
                auth_login(request, usuario)
                messages.success(request, 'Conta criada com sucesso! Bem-vindo(a) à Agenda Arretada.')
                return redirect(settings.LOGIN_REDIRECT_URL)
    
        else:
            messages.error(request, 'Por favor, corrija os campos destacados no formulário.')
    
    else:
        form = CadastroUsuarioForm()

    return render(
        request,
        'usuarios/cadastro.html',
        {
            'form': form,
        },
    )