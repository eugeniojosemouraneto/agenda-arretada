from django.conf import settings
from django.contrib import messages
from django.contrib.auth import login as auth_login
from django.contrib.auth import logout as auth_logout
from django.contrib.auth.decorators import login_required
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render
from django.views.decorators.http import require_POST

from usuarios.forms import LoginForm


def login_view(request: HttpRequest) -> HttpResponse:

    if request.user.is_authenticated:
        return redirect(settings.LOGIN_REDIRECT_URL)

    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
    
        if form.is_valid():
            usuario = form.get_user()
            auth_login(request, usuario)
            messages.success(request, f'Bem-vindo(a), {usuario.first_name or usuario.username}!')
    
            proxima_url = request.POST.get('next') or request.GET.get('next')
            # Redireciona para a página protegida que o usuário tentou acessar antes do login (`next`),
            # ou usa a tela inicial padrão (`LOGIN_REDIRECT_URL`) caso ele tenha entrado direto pelo `/login/`.
            return redirect(proxima_url or settings.LOGIN_REDIRECT_URL)
    
        messages.error(request, 'Usuário ou senha inválidos.')
    
    else:
        form = LoginForm(request)

    return render(
        request,
        'usuarios/login.html',
        {
            'form': form,

            # Repassa o parâmetro `next` da URL (GET) para o template HTML para mantê-lo em um campo oculto (<input type="hidden">)
            # e não perdê-lo quando o formulário de login for enviado via POST.
            'next': request.GET.get('next', ''),
        },
    )


@login_required
@require_POST
def logout_view(request: HttpRequest) -> HttpResponse:

    auth_logout(request)
    messages.info(request, 'Você saiu da sua conta com segurança.')
    
    return redirect(settings.LOGOUT_REDIRECT_URL)