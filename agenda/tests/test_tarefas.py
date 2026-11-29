import time
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from django.test import TestCase

from agenda.exceptions import (
    PermissaoNegadaError,
    RecursoNaoEncontradoError,
    RegraNegocioError,
)
from agenda.models import Area, Tarefa
from agenda.services import (
    alterar_status_tarefa,
    arquivar_area,
    criar_area,
    criar_tarefa,
    editar_tarefa,
    excluir_tarefa,
    listar_tarefas,
)
from usuarios.models import Usuario


class TarefaServiceTests(TestCase):
    def setUp(self) -> None:
        self.sp: ZoneInfo = ZoneInfo('America/Sao_Paulo')
        self.usuario_a: Usuario = Usuario.objects.create_user(
            username='tarefa_user_a',
            email='tfa@exemplo.com',
            password='SenhaForte123!',
        )
        self.usuario_b: Usuario = Usuario.objects.create_user(
            username='tarefa_user_b',
            email='tfb@exemplo.com',
            password='SenhaForte123!',
        )
        self.area_a: Area = criar_area(self.usuario_a, 'Estudos')
        self.area_b: Area = criar_area(self.usuario_b, 'Trabalho')

    def test_criar_tarefa_e_preenchimento_automatico_data_conclusao(self) -> None:
        tarefa_pendente: Tarefa = criar_tarefa(
            self.usuario_a,
            '  Ler capítulo 3  ',
            area_id=self.area_a.pk,
            prioridade=Tarefa.Prioridade.ALTA,
        )
        self.assertEqual(tarefa_pendente.nome, 'Ler capítulo 3')
        self.assertEqual(tarefa_pendente.status, Tarefa.Status.PENDENTE)
        self.assertIsNone(tarefa_pendente.data_conclusao)

        tarefa_concluida: Tarefa = criar_tarefa(
            self.usuario_a,
            'Configurar ambiente',
            status=Tarefa.Status.CONCLUIDA,
        )
        self.assertIsNotNone(tarefa_concluida.data_conclusao)

    def test_ciclo_de_status_preenche_preserva_e_limpa_data_conclusao(self) -> None:
        tarefa: Tarefa = criar_tarefa(self.usuario_a, 'Implementar testes')
        self.assertIsNone(tarefa.data_conclusao)

        # Concluir grava data_conclusao
        concluida: Tarefa = alterar_status_tarefa(
            self.usuario_a, tarefa.pk, Tarefa.Status.CONCLUIDA
        )
        timestamp_original = concluida.data_conclusao
        self.assertIsNotNone(timestamp_original)

        # Concluir novamente é idempotente e não sobrescreve timestamp original
        time.sleep(0.02)
        concluida_novamente: Tarefa = alterar_status_tarefa(
            self.usuario_a, tarefa.pk, Tarefa.Status.CONCLUIDA
        )
        self.assertEqual(concluida_novamente.data_conclusao, timestamp_original)

        # Reabrir limpa data_conclusao para None
        reaberta: Tarefa = alterar_status_tarefa(
            self.usuario_a, tarefa.pk, Tarefa.Status.EM_ANDAMENTO
        )
        self.assertIsNone(reaberta.data_conclusao)

        # Concluir via editar_tarefa também sincroniza data_conclusao
        editada_concluida: Tarefa = editar_tarefa(
            self.usuario_a, tarefa.pk, status=Tarefa.Status.CONCLUIDA
        )
        self.assertIsNotNone(editada_concluida.data_conclusao)

        # Encerrar como NAO_CONCLUIDA limpa data_conclusao
        nao_concluida: Tarefa = editar_tarefa(
            self.usuario_a, tarefa.pk, status=Tarefa.Status.NAO_CONCLUIDA
        )
        self.assertIsNone(nao_concluida.data_conclusao)

    def test_ordenacao_backlog_com_nulls_last_e_prioridade_decrescente(self) -> None:
        agora: datetime = datetime.now(tz=self.sp)

        criar_tarefa(self.usuario_a, 'Sem Prazo Baixa', prioridade=Tarefa.Prioridade.BAIXA)
        criar_tarefa(self.usuario_a, 'Sem Prazo Alta', prioridade=Tarefa.Prioridade.ALTA)
        criar_tarefa(
            self.usuario_a,
            'Prazo Longo Média',
            prioridade=Tarefa.Prioridade.MEDIA,
            data_encerramento=agora + timedelta(days=5),
        )
        criar_tarefa(
            self.usuario_a,
            'Prazo Curto Baixa',
            prioridade=Tarefa.Prioridade.BAIXA,
            data_encerramento=agora + timedelta(days=1),
        )
        criar_tarefa(
            self.usuario_a,
            'Prazo Curto Alta',
            prioridade=Tarefa.Prioridade.ALTA,
            data_encerramento=agora + timedelta(days=1),
        )
        criar_tarefa(
            self.usuario_a,
            'Atrasada',
            prioridade=Tarefa.Prioridade.MEDIA,
            data_encerramento=agora - timedelta(hours=2),
        )

        ordenadas: list[str] = list(
            listar_tarefas(self.usuario_a, apenas_ativas=True).values_list(
                'nome', flat=True
            )
        )
        self.assertEqual(
            ordenadas,
            [
                'Atrasada',
                'Prazo Curto Alta',
                'Prazo Curto Baixa',
                'Prazo Longo Média',
                'Sem Prazo Alta',
                'Sem Prazo Baixa',
            ],
        )

        self.assertEqual(
            list(listar_tarefas(self.usuario_a, atrasadas=True).values_list('nome', flat=True)),
            ['Atrasada'],
        )
        self.assertEqual(
            list(listar_tarefas(self.usuario_a, sem_prazo=True).values_list('nome', flat=True)),
            ['Sem Prazo Alta', 'Sem Prazo Baixa'],
        )

    def test_bloqueio_area_arquivada_e_preservacao_na_edicao(self) -> None:
        area_arquivada: Area = arquivar_area(
            self.usuario_a, criar_area(self.usuario_a, 'Arquivada').pk
        )

        with self.assertRaises(RegraNegocioError):
            criar_tarefa(
                self.usuario_a, 'Bloqueada', area_id=area_arquivada.pk
            )

        tarefa: Tarefa = criar_tarefa(
            self.usuario_a, 'Estudar Django', area_id=self.area_a.pk
        )
        arquivar_area(self.usuario_a, self.area_a.pk)

        # Manter área já vinculada é permitido
        editada: Tarefa = editar_tarefa(
            self.usuario_a,
            tarefa.pk,
            nome='Estudar Django ORM',
            area_id=self.area_a.pk,
        )
        self.assertEqual(editada.nome, 'Estudar Django ORM')
        self.assertEqual(editada.area_id, self.area_a.pk)

        # Trocar para outra área arquivada é bloqueado
        with self.assertRaises(RegraNegocioError):
            editar_tarefa(self.usuario_a, tarefa.pk, area_id=area_arquivada.pk)

    def test_isolamento_entre_usuarios_e_exclusao(self) -> None:
        with self.assertRaises(PermissaoNegadaError):
            criar_tarefa(
                self.usuario_a, 'Intruso', area_id=self.area_b.pk
            )

        tarefa_a: Tarefa = criar_tarefa(self.usuario_a, 'Tarefa Privada')
        self.assertEqual(listar_tarefas(self.usuario_b).count(), 0)

        with self.assertRaises(PermissaoNegadaError):
            editar_tarefa(self.usuario_b, tarefa_a.pk, nome='Invadida')

        with self.assertRaises(PermissaoNegadaError):
            alterar_status_tarefa(self.usuario_b, tarefa_a.pk, Tarefa.Status.CONCLUIDA)

        with self.assertRaises(PermissaoNegadaError):
            excluir_tarefa(self.usuario_b, tarefa_a.pk)

        excluir_tarefa(self.usuario_a, tarefa_a.pk)
        self.assertFalse(Tarefa.objects.filter(pk=tarefa_a.pk).exists())

        with self.assertRaises(RecursoNaoEncontradoError):
            excluir_tarefa(self.usuario_a, tarefa_a.pk)