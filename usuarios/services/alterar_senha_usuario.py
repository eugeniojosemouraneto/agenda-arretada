from django.core.exceptions import ValidationError
from django.db import transaction

from usuarios.models import Usuario


def alterar_senha_usuario(
    *,
    usuario_id: int,
    senha_atual: str,
    nova_senha: str,
) -> bool:
    if not senha_atual:
        raise ValidationError('A senha atual é obrigatória.')

    if not nova_senha:
        raise ValidationError('A nova senha é obrigatória.')

    try:
        usuario = Usuario.objects.get(pk=usuario_id)
        
    except Usuario.DoesNotExist as exc:
        raise ValidationError('Usuário não encontrado.') from exc

    if not usuario.check_password(senha_atual):
        raise ValidationError('A senha atual informada está incorreta.')

    with transaction.atomic():
        usuario.set_password(nova_senha)
        usuario.save(update_fields=['password'])

    return True