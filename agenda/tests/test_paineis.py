from datetime import date, datetime, timezone as dt_timezone
from zoneinfo import ZoneInfo

from django.test import TestCase

from agenda.models import Tarefa
from agenda.services import (
    converter_data_local_para_intervalo_utc,
    criar_evento,
    criar_tarefa,
    obter_resumo_do_dia,
    obter_resumo_semanal,
)
from usuarios.models import Usuario


class PaineisServiceTests(TestCase):
    def setUp(self) -> None:
        self.sp: ZoneInfo = ZoneInfo('America/Sao_Paulo')
        self.usuario_a: Usuario = Usuario.objects.create_user(
            username='painel_user_a',
            email='pa@exemplo.com',
            password='SenhaForte123!',
        )
        self.usuario_b: Usuario = Usuario.objects.create_user(
            username='painel_user_b',
            email='pb@exemplo.com',
            password='SenhaForte123!',
        )

    def test_conversao_data_local_para_intervalo_utc(self) -> None:
        data_local: date = date(2026, 11, 28)
        inicio_utc, fim_utc = converter_data_local_para_intervalo_utc(data_local)

        self.assertEqual(inicio_utc, datetime(2026, 11, 28, 3, 0, tzinfo=dt_timezone.utc))
        self.assertEqual(
            fim_utc, datetime(2026, 11, 29, 2, 59, 59, 999999, tzinfo=dt_timezone.utc)
        )

    def test_obter_resumo_do_dia_virada_meia_noite_e_eventos_multi_dias(self) -> None:
        data_alvo: date = date(2026, 11, 28)

        # Tarefa atrasada às 23:50 de ontem em SP (02:50 UTC de hoje, mas pertence a ontem localmente)
        criar_tarefa(
            self.usuario_a,
            'Atrasada Ontem Noite',
            data_encerramento=datetime(2026, 11, 27, 23, 50, tzinfo=self.sp),
        )
        # Tarefa atrasada já concluída NÃO deve aparecer em tarefas_atrasadas
        criar_tarefa(
            self.usuario_a,
            'Concluída Ontem',
            status=Tarefa.Status.CONCLUIDA,
            data_encerramento=datetime(2026, 11, 27, 15, 0, tzinfo=self.sp),
        )
        # Tarefa às 23:30 de hoje em SP (02:30 UTC de amanhã, mas pertence a hoje localmente)
        criar_tarefa(
            self.usuario_a,
            'Entrega Hoje 23h30',
            data_encerramento=datetime(2026, 11, 28, 23, 30, tzinfo=self.sp),
        )
        # Evento multi-dias atravessando hoje
        criar_evento(
            self.usuario_a,
            'Hackathon Fim de Semana',
            data_inicio=datetime(2026, 11, 27, 18, 0, tzinfo=self.sp),
            data_fim=datetime(2026, 11, 29, 18, 0, tzinfo=self.sp),
        )
        # Evento pontual hoje
        criar_evento(
            self.usuario_a,
            'Alinhamento Diário',
            data_inicio=datetime(2026, 11, 28, 10, 0, tzinfo=self.sp),
        )
        # Dados de outro usuário não devem vazar
        criar_tarefa(
            self.usuario_b,
            'Tarefa Usuário B',
            data_encerramento=datetime(2026, 11, 28, 12, 0, tzinfo=self.sp),
        )

        resumo = obter_resumo_do_dia(self.usuario_a, data_referencia=data_alvo)

        self.assertEqual(resumo['data_referencia'], data_alvo)
        self.assertEqual(
            list(resumo['tarefas_atrasadas'].values_list('nome', flat=True)),
            ['Atrasada Ontem Noite'],
        )
        self.assertEqual(
            list(resumo['tarefas_do_dia'].values_list('nome', flat=True)),
            ['Entrega Hoje 23h30'],
        )
        self.assertEqual(
            list(resumo['eventos_do_dia'].values_list('nome', flat=True)),
            ['Hackathon Fim de Semana', 'Alinhamento Diário'],
        )

    def test_obter_resumo_semanal_modos_e_eventos_multi_semanas(self) -> None:
        # Quarta-feira, 25/11/2026
        ref: date = date(2026, 11, 25)

        # Tarefa antes da segunda-feira (23/11/2026)
        criar_tarefa(
            self.usuario_a,
            'Atrasada Domingo Anterior',
            data_encerramento=datetime(2026, 11, 22, 18, 0, tzinfo=self.sp),
        )
        # Tarefa na quarta-feira (25/11/2026)
        criar_tarefa(
            self.usuario_a,
            'Entrega Quarta',
            data_encerramento=datetime(2026, 11, 25, 17, 0, tzinfo=self.sp),
        )
        # Tarefa na próxima terça-feira (01/12/2026: entra em PROXIMOS_7_DIAS, fica fora de CALENDARIO)
        criar_tarefa(
            self.usuario_a,
            'Entrega Próxima Terça',
            data_encerramento=datetime(2026, 12, 1, 12, 0, tzinfo=self.sp),
        )
        # Evento multi-semanas atravessando da semana anterior até quinta-feira (26/11/2026)
        criar_evento(
            self.usuario_a,
            'Sprint Multi-Semanas',
            data_inicio=datetime(2026, 11, 20, 9, 0, tzinfo=self.sp),
            data_fim=datetime(2026, 11, 26, 18, 0, tzinfo=self.sp),
        )

        # 1. Modo PROXIMOS_7_DIAS (25/11 a 01/12)
        res_7d = obter_resumo_semanal(
            self.usuario_a, data_referencia=ref, modo='PROXIMOS_7_DIAS'
        )
        self.assertEqual(res_7d['data_inicio'], date(2026, 11, 25))
        self.assertEqual(res_7d['data_fim'], date(2026, 12, 1))
        self.assertEqual(len(res_7d['dias']), 7)
        self.assertEqual(
            list(res_7d['eventos_da_semana'].values_list('nome', flat=True)),
            ['Sprint Multi-Semanas'],
        )
        self.assertEqual(
            list(res_7d['tarefas_da_semana'].values_list('nome', flat=True)),
            ['Entrega Quarta', 'Entrega Próxima Terça'],
        )
        # Dia 0 (25/11) e Dia 1 (26/11) contêm o evento; Dia 2 (27/11) não
        self.assertEqual([ev.nome for ev in res_7d['dias'][0]['eventos']], ['Sprint Multi-Semanas'])
        self.assertEqual([ev.nome for ev in res_7d['dias'][1]['eventos']], ['Sprint Multi-Semanas'])
        self.assertEqual([ev.nome for ev in res_7d['dias'][2]['eventos']], [])

        # 2. Modo CALENDARIO (Seg 23/11 a Dom 29/11)
        res_cal = obter_resumo_semanal(
            self.usuario_a, data_referencia=ref, modo='CALENDARIO'
        )
        self.assertEqual(res_cal['data_inicio'], date(2026, 11, 23))
        self.assertEqual(res_cal['data_fim'], date(2026, 11, 29))
        self.assertEqual(
            list(res_cal['tarefas_atrasadas'].values_list('nome', flat=True)),
            ['Atrasada Domingo Anterior'],
        )
        self.assertEqual(
            list(res_cal['tarefas_da_semana'].values_list('nome', flat=True)),
            ['Entrega Quarta'],
        )
        self.assertEqual(
            list(res_cal['eventos_da_semana'].values_list('nome', flat=True)),
            ['Sprint Multi-Semanas'],
        )

        # 3. Modo inválido dispara ValueError
        with self.assertRaises(ValueError):
            obter_resumo_semanal(
                self.usuario_a, data_referencia=ref, modo='INVALIDO'  # type: ignore[arg-type]
            )