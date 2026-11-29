from django.test import TestCase
from django.utils import timezone

from agenda.exceptions import (
    AreaDuplicadaError,
    PermissaoNegadaError,
    RecursoNaoEncontradoError,
)
from agenda.models import Area, Evento, Tarefa
from agenda.services import (
    PALETA_CORES_AREA,
    arquivar_area,
    criar_area,
    criar_evento,
    criar_tarefa,
    desarquivar_area,
    editar_area,
    excluir_area,
    listar_areas,
)
from usuarios.models import Usuario


class AreaServiceTests(TestCase):
    def setUp(self) -> None:
        self.usuario_a: Usuario = Usuario.objects.create_user(
            username='usuario_a',
            email='a@exemplo.com',
            password='SenhaForte123!',
        )
        self.usuario_b: Usuario = Usuario.objects.create_user(
            username='usuario_b',
            email='b@exemplo.com',
            password='SenhaForte123!',
        )

    def test_criar_e_listar_areas_com_isolamento_entre_usuarios(self) -> None:
        area_a1: Area = criar_area(self.usuario_a, '  Trabalho  ', descricao='Projetos')
        area_a2: Area = criar_area(self.usuario_a, 'Faculdade', cor='#112233')
        criar_area(self.usuario_b, 'Trabalho')

        self.assertEqual(area_a1.nome, 'Trabalho')
        self.assertIn(area_a1.cor, PALETA_CORES_AREA)
        self.assertEqual(area_a2.cor, '#112233')

        areas_a: list[str] = list(
            listar_areas(self.usuario_a).values_list('nome', flat=True)
        )
        self.assertEqual(areas_a, ['Faculdade', 'Trabalho'])

    def test_unicidade_de_nome_case_insensitive_por_usuario(self) -> None:
        criar_area(self.usuario_a, 'Saúde')

        with self.assertRaises(AreaDuplicadaError):
            criar_area(self.usuario_a, 'saúde')

        # Outro usuário pode criar área com o mesmo nome sem conflito
        area_b: Area = criar_area(self.usuario_b, 'saúde')
        self.assertEqual(area_b.usuario, self.usuario_b)

    def test_validar_nome_vazio_e_cor_vazia(self) -> None:
        with self.assertRaises(ValueError):
            criar_area(self.usuario_a, '   ')

        # Na criação, cor em branco usa a sugestão automática da paleta
        area_auto: Area = criar_area(self.usuario_a, 'Finanças', cor='   ')
        self.assertIn(area_auto.cor, PALETA_CORES_AREA)

        # Na edição, enviar cor vazia dispara ValueError
        with self.assertRaises(ValueError):
            editar_area(self.usuario_a, area_auto.pk, cor='   ')

    def test_editar_area_valida_unicidade_e_posse(self) -> None:
        area1: Area = criar_area(self.usuario_a, 'Estudos')
        criar_area(self.usuario_a, 'Lazer')

        with self.assertRaises(AreaDuplicadaError):
            editar_area(self.usuario_a, area1.pk, nome='lazer')

        editada: Area = editar_area(
            self.usuario_a,
            area1.pk,
            nome='Estudos Avançados',
            descricao='Pós-graduação',
            cor='#ABCDEF',
        )
        self.assertEqual(editada.nome, 'Estudos Avançados')
        self.assertEqual(editada.descricao, 'Pós-graduação')
        self.assertEqual(editada.cor, '#ABCDEF')

        with self.assertRaises(PermissaoNegadaError):
            editar_area(self.usuario_b, area1.pk, nome='Invadida')

        with self.assertRaises(RecursoNaoEncontradoError):
            editar_area(self.usuario_a, 999999, nome='Inexistente')

    def test_arquivar_e_desarquivar_idempotentes_e_filtro_listagem(self) -> None:
        area_ativa: Area = criar_area(self.usuario_a, 'Ativa')
        area_arq: Area = criar_area(self.usuario_a, 'Antiga')

        arquivada_1: Area = arquivar_area(self.usuario_a, area_arq.pk)
        data_original = arquivada_1.data_arquivamento
        self.assertTrue(arquivada_1.foi_arquivado)
        self.assertIsNotNone(data_original)

        # Segunda chamada não sobrescreve data_arquivamento
        arquivada_2: Area = arquivar_area(self.usuario_a, area_arq.pk)
        self.assertEqual(arquivada_2.data_arquivamento, data_original)

        # Listagem padrão oculta arquivadas; incluir_arquivadas=True exibe todas
        self.assertEqual(
            list(listar_areas(self.usuario_a).values_list('nome', flat=True)),
            ['Ativa'],
        )
        self.assertEqual(
            list(
                listar_areas(self.usuario_a, incluir_arquivadas=True).values_list(
                    'nome', flat=True
                )
            ),
            ['Antiga', 'Ativa'],
        )

        desarquivada: Area = desarquivar_area(self.usuario_a, area_arq.pk)
        self.assertFalse(desarquivada.foi_arquivado)
        self.assertIsNone(desarquivada.data_arquivamento)
        self.assertEqual(listar_areas(self.usuario_a).count(), 2)
        self.assertEqual(area_ativa.usuario, self.usuario_a)

    def test_excluir_area_desvinculando_itens_por_padrao(self) -> None:
        area: Area = criar_area(self.usuario_a, 'Projeto X')
        evento: Evento = criar_evento(
            self.usuario_a, 'Reunião Kickoff', data_inicio=timezone.now(), area_id=area.pk
        )
        tarefa: Tarefa = criar_tarefa(
            self.usuario_a, 'Definir escopo', area_id=area.pk
        )

        excluir_area(self.usuario_a, area.pk, excluir_itens=False)

        self.assertFalse(Area.objects.filter(pk=area.pk).exists())
        evento.refresh_from_db()
        tarefa.refresh_from_db()
        self.assertIsNone(evento.area)
        self.assertIsNone(tarefa.area)

    def test_excluir_area_em_cascata_e_protecao_de_terceiros(self) -> None:
        area: Area = criar_area(self.usuario_a, 'Projeto Y')
        evento: Evento = criar_evento(
            self.usuario_a, 'Demo Final', data_inicio=timezone.now(), area_id=area.pk
        )
        tarefa: Tarefa = criar_tarefa(
            self.usuario_a, 'Preparar slides', area_id=area.pk
        )

        with self.assertRaises(PermissaoNegadaError):
            excluir_area(self.usuario_b, area.pk, excluir_itens=True)

        excluir_area(self.usuario_a, area.pk, excluir_itens=True)

        self.assertFalse(Area.objects.filter(pk=area.pk).exists())
        self.assertFalse(Evento.objects.filter(pk=evento.pk).exists())
        self.assertFalse(Tarefa.objects.filter(pk=tarefa.pk).exists())