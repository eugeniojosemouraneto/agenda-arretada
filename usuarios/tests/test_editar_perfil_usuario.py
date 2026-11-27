from django.core.exceptions import ValidationError
from django.test import TestCase

from usuarios.services import criar_usuario, editar_perfil_usuario


class TestEditarPerfilUsuario(TestCase):
    def setUp(self):
        self.usuario = criar_usuario(
            username='eugenio',
            email='eugenio@exemplo.com',
            password='SenhaForte123!',
            first_name='Eugenio',
            last_name='Jose',
            telefone='62999998888',
        )
        self.outro_usuario = criar_usuario(
            username='maria',
            email='maria@exemplo.com',
            password='SenhaForte123!',
        )

    def test_atualiza_nome_e_sobrenome_com_sucesso(self):
        # Arrange
        novo_nome = 'Eugenio Jose'
        novo_sobrenome = 'Moura Neto'

        # Act
        usuario_atualizado = editar_perfil_usuario(
            usuario_id=self.usuario.id,
            first_name=novo_nome,
            last_name=novo_sobrenome,
        )

        # Assert
        self.usuario.refresh_from_db()
        self.assertEqual(usuario_atualizado.first_name, 'Eugenio Jose')
        self.assertEqual(usuario_atualizado.last_name, 'Moura Neto')
        self.assertEqual(self.usuario.first_name, 'Eugenio Jose')
        self.assertEqual(self.usuario.last_name, 'Moura Neto')

    def test_telefone_vazio_salva_none(self):
        # Arrange
        self.assertEqual(self.usuario.telefone, '62999998888')

        # Act
        usuario_atualizado = editar_perfil_usuario(
            usuario_id=self.usuario.id,
            telefone='',
        )

        # Assert
        self.usuario.refresh_from_db()
        self.assertIsNone(usuario_atualizado.telefone)
        self.assertIsNone(self.usuario.telefone)

    def test_nao_permite_email_ja_usado_por_outro_usuario(self):
        # Arrange
        email_em_uso = 'MARIA@EXEMPLO.COM'

        # Act & Assert
        with self.assertRaises(ValidationError) as contexto:
            editar_perfil_usuario(
                usuario_id=self.usuario.id,
                email=email_em_uso,
            )

        self.assertIn('e-mail já está em uso por outro usuário', contexto.exception.messages[0])

    def test_permite_manter_proprio_email_sem_erro(self):
        # Arrange
        proprio_email = 'EUGENIO@EXEMPLO.COM'

        # Act
        usuario_atualizado = editar_perfil_usuario(
            usuario_id=self.usuario.id,
            email=proprio_email,
            first_name='Eugenio Atualizado',
        )

        # Assert
        self.usuario.refresh_from_db()
        self.assertEqual(usuario_atualizado.email, 'eugenio@exemplo.com')
        self.assertEqual(self.usuario.first_name, 'Eugenio Atualizado')