from django.core.exceptions import ValidationError
from django.test import TestCase

from usuarios.models import Usuario
from usuarios.services import criar_usuario


class TestCriarUsuario(TestCase):
    """
    Suíte de testes unitários para o caso de uso `criar_usuario`.
    Cada método test_* valida uma única regra de negócio de forma isolada.
    """

    def setUp(self):
        """
        Método executado automaticamente pelo Django ante de cada teste.
        Ele teem o proposito de preparar dados padrão reutilizáveis, evitando repetição de código,

        """
        self.dados_base = {
            'username': 'Eugenio',
            'email': 'eugenio@exemplo.com',
            'password': 'SenhaForte123!',
            'first_name': 'Eugenio',
            'last_name': 'Moura',
            'telefone': '(62) 99999-8888',
        }


    def test_cria_usuario_com_sucesso_e_salva_senha_como_hash(self):
        """
        Garante o caminho feliz: o usuário é gravado no banco e a senha 
        nunca fica exposta em texto puro (deve passar pelo set_password).
        """
        
        # Arrange (Preparação): cria uma cópia independente do dicionário base
        # para não alterar self.dados_base caso precisemos modificá-lo.
        dados = self.dados_base.copy()

        # Act (Ação): executa o serviço desempacotando o dicionário como argumentos nomeados (**kwargs).
        usuario = criar_usuario(**dados)

        # Assert (Verificação): confere se o estado final do banco e do objeto está correto.
        self.assertEqual(Usuario.objects.count(), 1)
        self.assertEqual(usuario.username, 'Eugenio')
        self.assertEqual(usuario.email, 'eugenio@exemplo.com')
        # Garante que a senha gravada no banco NÃO é a string original em texto plano.
        self.assertNotEqual(usuario.password, 'SenhaForte123!')
        # Usa o método oficial do Django para validar se o hash armazenado corresponde à senha original.
        self.assertTrue(usuario.check_password('SenhaForte123!'))

    def test_normaliza_telefone_removendo_caracteres_nao_numericos(self):
        """
        Garante que máscaras como parênteses, espaços e hífens sejam removidas
        antes de salvar no banco, mantendo apenas os dígitos.
        """
        # Arrange: define explicitamente um telefone formatado.
        dados = self.dados_base.copy()
        dados['telefone'] = '(62) 99999-8888'

        # Act: cria o usuário através do serviço.
        usuario = criar_usuario(**dados)

        # Assert: verifica se apenas os números foram persistidos.
        self.assertEqual(usuario.telefone, '62999998888')

    def test_nao_permite_username_duplicado_ignorando_caixa(self):
        """
        Garante a regra de unicidade de username mesmo quando a capitalização
        muda ('Eugenio' vs 'eugenio'), evitando contas duplicadas por diferença de maiúsculas.
        """
        # Arrange: primeiro, cria o usuário original ('Eugenio') no banco de testes.
        criar_usuario(**self.dados_base)
        
        # Prepara um segundo cadastro com o mesmo username em minúsculo ('eugenio'),
        # mas com um e-mail diferente para garantir que o erro venha exclusivamente do username.
        dados_duplicados = self.dados_base.copy()
        dados_duplicados['username'] = 'eugenio'
        dados_duplicados['email'] = 'outro@exemplo.com'

        # Act & Assert: o bloco `with self.assertRaises(ValidationError)` passa no teste
        # SOMENTE se o código interno disparar ValidationError. Se criar o usuário, o teste falha.
        # `as contexto` captura a exceção lançada para podermos inspecionar a mensagem.
        with self.assertRaises(ValidationError) as contexto:
            criar_usuario(**dados_duplicados)

        # Confere se a mensagem de erro devolvida é realmente a do username duplicado.
        self.assertIn('nome de usuário já está em uso', contexto.exception.messages[0])

    def test_nao_permite_email_duplicado(self):
        """
        Garante que dois usuários não possam compartilhar o mesmo e-mail,
        mesmo que digitado em letras maiúsculas.
        """
        # Arrange: cria o primeiro usuário ('eugenio@exemplo.com').
        criar_usuario(**self.dados_base)

        # Prepara um segundo usuário com username inédito, mas e-mail repetido em caixa alta.
        dados_duplicados = self.dados_base.copy()
        dados_duplicados['username'] = 'outro_usuario'
        dados_duplicados['email'] = 'EUGENIO@EXEMPLO.COM'

        # Act & Assert: exige que o serviço bloqueie a operação lançando ValidationError.
        with self.assertRaises(ValidationError) as contexto:
            criar_usuario(**dados_duplicados)

        self.assertIn('e-mail já está cadastrado', contexto.exception.messages[0])

    def test_nao_permite_username_vazio(self):
        """
        Garante que um username contendo apenas espaços em branco seja rejeitado
        após a limpeza (.strip()) feita pelo serviço.
        """
        # Arrange: substitui o username por espaços em branco.
        dados = self.dados_base.copy()
        dados['username'] = '   '

        # Act & Assert: verifica o lançamento da validação de obrigatoriedade.
        with self.assertRaises(ValidationError) as contexto:
            criar_usuario(**dados)

        self.assertIn('nome de usuário é obrigatório', contexto.exception.messages[0])

    def test_nao_permite_email_vazio(self):
        """
        Garante que um e-mail contendo apenas espaços em branco seja rejeitado.
        """
        # Arrange: substitui o e-mail por espaços em branco.
        dados = self.dados_base.copy()
        dados['email'] = '   '

        # Act & Assert: verifica o lançamento da validação de obrigatoriedade do e-mail.
        with self.assertRaises(ValidationError) as contexto:
            criar_usuario(**dados)

        self.assertIn('e-mail é obrigatório', contexto.exception.messages[0])

    def test_nao_permite_senha_vazia(self):
        """
        Garante que o serviço não permita criar um usuário sem senha definida.
        """
        # Arrange: define senha vazia.
        dados = self.dados_base.copy()
        dados['password'] = ''

        # Act & Assert: verifica o lançamento da validação de obrigatoriedade da senha.
        with self.assertRaises(ValidationError) as contexto:
            criar_usuario(**dados)

        self.assertIn('senha é obrigatória', contexto.exception.messages[0])