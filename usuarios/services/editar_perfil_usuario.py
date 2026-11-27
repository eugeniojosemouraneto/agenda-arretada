from django.core.exceptions import ValidationError
from django.db import transaction

from usuarios.models import Usuario
from usuarios.services import _normalizar_telefone


def editar_perfil_usuario(
    *,
    usuario_id: int,
    first_name: str | None = None,
    last_name: str | None = None,
    email: str | None = None,
    telefone: str | None = None,
) -> Usuario:

    try:
        usuario = Usuario.objects.get(pk = usuario_id)

    except Usuario.DoesNotExist as exc:
        raise ValidationError('Usuário não encontrado.') from exc

    if email is not None:
        email_limpo = email.strip().lower()

        if not email_limpo:
            raise ValidationError('O e-mail é obrigatório.')

        conflito_email = (
            Usuario.objects.filter(email__iexact=email_limpo)
            .exclude(pk=usuario.pk)
            .exists()
        )

        if conflito_email:
            raise ValidationError('Este e-mail já está em uso por outro usuário.')

        usuario.email = email_limpo

    if first_name is not None:
        usuario.first_name = first_name.strip()

    if last_name is not None:
        usuario.last_name = last_name.strip()

    if telefone is not None:
        usuario.telefone = _normalizar_telefone(telefone)

    with transaction.atomic():
        usuario.full_clean(exclude=['password'])
        usuario.save()

    return usuario