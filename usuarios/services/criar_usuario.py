import re
from django.core.exceptions import ValidationError
from django.db import transaction

from usuarios.models import Usuario


def _normalizar_telefone(telefone: str | None) -> str | None:
    if not telefone:
        return None

    digitos = re.sub(r'\D', '', telefone.strip())

    return digitos or None

def criar_usuario(
    *,
    username: str,
    email: str,
    password: str,
    first_name: str = '',
    last_name: str = '',
    telefone: str | None = None,
) -> Usuario:
    
    username_limpo = username.strip()
    email_limpo = email.strip()

    if not username_limpo:
        raise ValidationError('O nome de usuário é obrigatório.')

    if not email_limpo:
        raise ValidationError('O e-mail é obrigatório.')

    if not password:
        raise ValidationError('A senha é obrigatória.')

    if Usuario.objects.filter(username__iexact=username_limpo).exists():
        raise ValidationError('Este nome de usuário já está em uso.')

    if Usuario.objects.filter(email__iexact=email_limpo).exists():
        raise ValidationError('Este e-mail já está cadastrado.')

    telefone_normalizado = _normalizar_telefone(telefone)

    with transaction.atomic():
        usuario = Usuario(
            username=username_limpo,
            email=email_limpo,
            first_name=first_name.strip(),
            last_name=last_name.strip(),
            telefone=telefone_normalizado,
        )
        usuario.set_password(password)
        usuario.full_clean(exclude=['password'])
        usuario.save()

    return usuario