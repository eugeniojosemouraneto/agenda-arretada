from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

from django.test import TestCase

from agenda.exceptions import (
    DataInvalidaError,
    PermissaoNegadaError,
    RecursoNaoEncontradoError,
    RegraNegocioError,
)
from agenda.models import Area, Evento
from agenda.services import (
    alterar_status_evento,
    arquivar_area,
    criar_area,
    criar_evento,
    editar_evento,
    excluir_evento,
    listar_eventos,
)
from usuarios.models import Usuario


class EventoServiceTests(TestCase):
    def setUp(self) -> None:
        self.sp: ZoneInfo = ZoneInfo('America/Sao_Paulo')
        self.usuario_a: Usuario = Usuario.objects.create_user(
            username='evento_user_a',
            email='eva@exemplo.com',
            password='SenhaForte123!',
        )
        self.usuario_b: Usuario = Usuario.objects.create_user(
            username='evento_user_b',
            email='evb@exemplo.com',
            password='SenhaForte123!',
        )
        self.area_a: Area = criar_area(self.usuario_a, 'Trabalho')
        self.area_b: Area = criar_area(self.usuario_b, 'Pessoal')

    def test_criar_evento_valido_e_default_data_fim(self) -> None:
        inicio: datetime = datetime(2026, 11, 28, 14, 0, tzinfo=self.sp)
        evento: Evento = criar_evento(
            self.usuario_a,
            '  Consulta Médica  ',
            data_inicio=inicio,
            area_id=self.area_a.pk,
            local_ou_link='Clínica Central',
        )

        self.assertEqual(evento.nome, 'Consulta Médica')
        self.assertEqual(evento.data_fim, inicio)
        self.assertEqual(evento.status, Evento.Status.NAO_OCORREU)
        self.assertEqual(evento.area, self.area_a)

    def test_validar_data_fim_anterior_a_data_inicio(self) -> None:
        inicio: datetime = datetime(2026, 11, 28, 14, 0, tzinfo=self.sp)
        fim_invalido: datetime = inicio - timedelta(minutes=30)

        with self.assertRaises(DataInvalidaError):
            criar_evento(
                self.usuario_a,
                'Reunião Inválida',
                data_inicio=inicio,
                data_fim=fim_invalido,
            )

        evento_valido: Evento = criar_evento(
            self.usuario_a,
            'Reunião Válida',
            data_inicio=inicio,
            data_fim=inicio + timedelta(hours=1),
        )
        with self.assertRaises(DataInvalidaError):
            editar_evento(self.usuario_a, evento_valido.pk, data_fim=fim_invalido)

    def test_bloqueio_area_arquivada_na_criacao_e_preservacao_na_edicao(self) -> None:
        area_arquivada: Area = arquivar_area(
            self.usuario_a, criar_area(self.usuario_a, 'Arquivada').pk
        )
        inicio: datetime = datetime(2026, 11, 28, 9, 0, tzinfo=self.sp)

        with self.assertRaises(RegraNegocioError):
            criar_evento(
                self.usuario_a,
                'Evento Bloqueado',
                data_inicio=inicio,
                area_id=area_arquivada.pk,
            )

        # Cria vinculado à área ativa e arquiva a área depois
        evento: Evento = criar_evento(
            self.usuario_a,
            'Workshop',
            data_inicio=inicio,
            area_id=self.area_a.pk,
        )
        arquivar_area(self.usuario_a, self.area_a.pk)

        # Manter a própria área já vinculada continua permitido
        editado: Evento = editar_evento(
            self.usuario_a,
            evento.pk,
            nome='Workshop Atualizado',
            area_id=self.area_a.pk,
        )
        self.assertEqual(editado.nome, 'Workshop Atualizado')
        self.assertEqual(editado.area_id, self.area_a.pk)

        # Trocar para outra área arquivada é bloqueado
        with self.assertRaises(RegraNegocioError):
            editar_evento(self.usuario_a, evento.pk, area_id=area_arquivada.pk)

    def test_isolamento_entre_usuarios_em_todas_operacoes(self) -> None:
        inicio: datetime = datetime(2026, 11, 28, 10, 0, tzinfo=self.sp)

        with self.assertRaises(PermissaoNegadaError):
            criar_evento(
                self.usuario_a,
                'Intruso na área B',
                data_inicio=inicio,
                area_id=self.area_b.pk,
            )

        evento_a: Evento = criar_evento(self.usuario_a, 'Evento Privado', data_inicio=inicio)
        self.assertEqual(listar_eventos(self.usuario_b).count(), 0)

        with self.assertRaises(PermissaoNegadaError):
            editar_evento(self.usuario_b, evento_a.pk, nome='Hackeado')

        with self.assertRaises(PermissaoNegadaError):
            alterar_status_evento(self.usuario_b, evento_a.pk, Evento.Status.CANCELADO)

        with self.assertRaises(PermissaoNegadaError):
            excluir_evento(self.usuario_b, evento_a.pk)

    def test_filtro_sobreposicao_de_eventos_multi_dias(self) -> None:
        # Evento 1: 24/11 a 26/11 (atravessa o início da janela 25/11..27/11)
        criar_evento(
            self.usuario_a,
            'Congresso',
            data_inicio=datetime(2026, 11, 24, 8, 0, tzinfo=self.sp),
            data_fim=datetime(2026, 11, 26, 18, 0, tzinfo=self.sp),
        )
        # Evento 2: 26/11 a 29/11 (atravessa o fim da janela)
        criar_evento(
            self.usuario_a,
            'Retiro',
            data_inicio=datetime(2026, 11, 26, 9, 0, tzinfo=self.sp),
            data_fim=datetime(2026, 11, 29, 17, 0, tzinfo=self.sp),
        )
        # Evento 3: 20/11 a 23/11 (fora da janela)
        criar_evento(
            self.usuario_a,
            'Passado',
            data_inicio=datetime(2026, 11, 20, 8, 0, tzinfo=self.sp),
            data_fim=datetime(2026, 11, 23, 18, 0, tzinfo=self.sp),
        )

        janela_inicio: datetime = datetime(2026, 11, 25, 0, 0, tzinfo=self.sp)
        janela_fim: datetime = datetime(2026, 11, 27, 23, 59, tzinfo=self.sp)

        nomes: list[str] = list(
            listar_eventos(
                self.usuario_a, inicio=janela_inicio, fim=janela_fim
            ).values_list('nome', flat=True)
        )
        self.assertEqual(nomes, ['Congresso', 'Retiro'])

    def test_alterar_status_e_excluir_evento(self) -> None:
        evento: Evento = criar_evento(
            self.usuario_a,
            'Aula Prática',
            data_inicio=datetime(2026, 11, 28, 19, 0, tzinfo=self.sp),
        )

        atualizado: Evento = alterar_status_evento(
            self.usuario_a, evento.pk, Evento.Status.PARTICIPEI
        )
        self.assertEqual(atualizado.status, Evento.Status.PARTICIPEI)

        with self.assertRaises(ValueError):
            alterar_status_evento(self.usuario_a, evento.pk, 'INVALIDO')

        excluir_evento(self.usuario_a, evento.pk)
        self.assertFalse(Evento.objects.filter(pk=evento.pk).exists())

        with self.assertRaises(RecursoNaoEncontradoError):
            excluir_evento(self.usuario_a, evento.pk)