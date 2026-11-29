from .autenticacao import (
    CadastroUsuarioForm, 
    LoginForm
)

from .perfil import (
    AlterarSenhaForm, 
    EditarPerfilForm
)

__all__ = [
    # Autenticação
    'CadastroUsuarioForm',
    'LoginForm',

    # Perfil
    'AlterarSenhaForm',
    'EditarPerfilForm',
]