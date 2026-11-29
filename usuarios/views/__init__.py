from .autenticacao import (
    login_view, 
    logout_view
)

from .cadastro import (
    cadastro_view
)

from .perfil import (
    perfil_view
)


__all__ = [
    # Autenticação
    'login_view',
    'logout_view',

    # Cadastro
    'cadastro_view',

    # Perfil
    'perfil_view',
]