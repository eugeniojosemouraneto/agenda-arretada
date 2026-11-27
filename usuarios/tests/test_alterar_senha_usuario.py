from django.core.exceptions import ValidationError
from django.test import TestCase

from usuarios.services import alterar_senha_usuario, criar_usuario


class TestAlterarSenhaUsuario(TestCase):
    def setUp(self):
        self.senha_inicial = 'SenhaAntiga123!'
        self.usuario = criar_usuario(
            username='eugenio',
            email='eugenio@exemplo.com',
            password=self.senha_inicial,
        )

    def test_recusa_alteracao_quando_senha_atual_esta_incorreta(self):
        # Arrange
        senha_errada = 'SenhaErrada999!'
        nova_senha = 'NovaSenha456!'

        # Act & Assert
        with self.assertRaises(ValidationError) as contexto:
            alterar_senha_usuario(
                usuario_id=self.usuario.id,
                senha_atual=senha_errada,
                nova_senha=nova_senha,
            )

        self.assertIn('senha atual informada está incorreta', contexto.exception.messages[0])
        self.usuario.refresh_from_db()
        self.assertTrue(self.usuario.check_password(self.senha_inicial))
        self.assertFalse(self.usuario.check_password(nova_senha))

    def test_altera_senha_com_sucesso_quando_senha_atual_esta_correta(self):
        # Arrange
        nova_senha = 'NovaSenha456!'

        # Act
        resultado = alterar_senha_usuario(
            usuario_id=self.usuario.id,
            senha_atual=self.senha_inicial,
            nova_senha=nova_senha,
        )

        # Assert
        self.assertTrue(resultado)
        self.usuario.refresh_from_db()
        self.assertTrue(self.usuario.check_password(nova_senha))
        self.assertFalse(self.usuario.check_password(self.senha_inicial))