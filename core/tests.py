from datetime import date, time

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import (AgradecimentoCoin, DiaCoin, EdicaoCoin, LocalCoin, ObjetivoCoin,
                     SessaoCoin, TrilhaCoin, contagem, hora_curta)
from .views import _agenda_do_dia


class AjudantesCoinTests(TestCase):
    def test_hora_curta(self):
        self.assertEqual(hora_curta(time(19)), '19h')
        self.assertEqual(hora_curta(time(19, 30)), '19h30')
        self.assertEqual(hora_curta(time(9, 5)), '9h05')

    def test_contagem(self):
        self.assertEqual(contagem(1, 'dia', 'dias'), 'um dia')
        self.assertEqual(contagem(3, 'dia', 'dias'), 'três dias')
        self.assertEqual(contagem(2, 'trilha', 'trilhas', feminino=True), 'duas trilhas')
        self.assertEqual(contagem(12, 'dia', 'dias'), '12 dias')


class EdicaoCoinTests(TestCase):
    def setUp(self):
        EdicaoCoin.objects.all().delete()
        self.ed = EdicaoCoin.objects.create(numero=2, ano=2027, tema='Tema', boas_vindas='Oi')

    def dia(self, d, **kw):
        return DiaCoin.objects.create(edicao=self.ed, data=d, titulo='Dia', inicio=time(19), fim=time(22), **kw)

    def test_periodo_no_mesmo_mes(self):
        self.dia(date(2027, 11, 10))
        self.dia(date(2027, 11, 12))
        self.assertEqual(self.ed.periodo, '10 a 12 de novembro de 2027')

    def test_periodo_entre_meses_e_dia_unico(self):
        self.dia(date(2027, 10, 30))
        self.assertEqual(self.ed.periodo, '30 de outubro de 2027')
        self.dia(date(2027, 11, 2))
        self.assertEqual(self.ed.periodo, '30 de outubro a 2 de novembro de 2027')

    def test_resumo_da_programacao(self):
        self.assertEqual(self.ed.resumo_programacao, '')
        for n in range(7):
            self.dia(date(2027, 11, 1 + n))
        TrilhaCoin.objects.create(edicao=self.ed, nome='T1', tema='x')
        self.assertEqual(self.ed.resumo_programacao, 'Sete dias, uma trilha')
        self.ed.programacao_resumo = 'Uma semana inteira'
        self.assertEqual(self.ed.resumo_programacao, 'Uma semana inteira')

    def test_destaque_no_texto_e_escape(self):
        self.ed.boas_vindas = 'A **CognitoIn** <script>'
        self.assertEqual(self.ed.boas_vindas_html, 'A <strong>CognitoIn</strong> &lt;script&gt;')

    def test_instagram_e_lista_da_comunidade(self):
        self.ed.instagram = 'https://www.instagram.com/cognitoin2027/'
        self.ed.comunidade_itens = 'Avisos, , Horários '
        self.assertEqual(self.ed.instagram_usuario, '@cognitoin2027')
        self.assertEqual(self.ed.lista_comunidade, ['Avisos', 'Horários'])

    def test_so_uma_edicao_ativa(self):
        nova = EdicaoCoin.objects.create(numero=3, ano=2028, tema='T', boas_vindas='x', ativa=True)
        self.ed.refresh_from_db()
        self.assertFalse(self.ed.ativa)
        self.assertTrue(nova.ativa)

    def test_lugar_do_dia(self):
        local = LocalCoin.objects.create(nome='Centro', nome_curto='CEP')
        d = self.dia(date(2027, 11, 10), local=local, sala='Auditório 1')
        self.assertEqual(d.lugar, 'CEP · Auditório 1')
        self.assertEqual(d.horario, '19h às 22h')
        self.assertEqual(f"{d.dia_semana_curto} · {d.data_curta}", 'Qua · 10/11')


class AgendaCoinTests(TestCase):
    def setUp(self):
        self.ed = EdicaoCoin.objects.create(numero=9, ano=2030, tema='T', boas_vindas='x', ativa=False)
        self.t1 = TrilhaCoin.objects.create(edicao=self.ed, nome='T1', tema='a', ordem=0)
        self.t2 = TrilhaCoin.objects.create(edicao=self.ed, nome='T2', tema='b', ordem=1)
        self.t3 = TrilhaCoin.objects.create(edicao=self.ed, nome='T3', tema='c', ordem=2)
        self.d = DiaCoin.objects.create(edicao=self.ed, data=date(2030, 1, 1), titulo='D', inicio=time(9), fim=time(12))

    def sessao(self, h, trilha=None, tipo='normal', titulo='S'):
        return SessaoCoin.objects.create(dia=self.d, horario=h, trilha=trilha, titulo=titulo, tipo=tipo)

    def test_tres_trilhas_paralelas_e_intervalo_na_linha_toda(self):
        self.sessao(time(9), self.t1)
        self.sessao(time(9), self.t3)
        self.sessao(time(10), tipo='intervalo', titulo='Coffee')
        self.sessao(time(11), self.t2)
        agenda = _agenda_do_dia(self.d, {self.t2.id: True})
        self.assertEqual([c['trilha'].nome for c in agenda['colunas']], ['T1', 'T2', 'T3'])
        self.assertEqual([c['alt'] for c in agenda['colunas']], [False, True, False])
        nove, dez, onze = agenda['linhas']
        self.assertFalse(nove['inteira'])
        self.assertEqual([len(c['sessoes']) for c in nove['celulas']], [1, 0, 1])
        self.assertEqual(nove['celulas'][2]['coluna']['trilha'].nome, 'T3')
        self.assertTrue(dez['inteira'])
        self.assertEqual(dez['tipo'], 'intervalo')
        self.assertEqual([len(c['sessoes']) for c in onze['celulas']], [0, 1, 0])

    def test_uma_trilha_so_nao_vira_coluna(self):
        self.sessao(time(9), self.t1)
        self.sessao(time(10))
        agenda = _agenda_do_dia(self.d, {})
        self.assertEqual(agenda['colunas'], [])
        self.assertTrue(all(l['inteira'] for l in agenda['linhas']))

    def test_trilha_de_outra_edicao_nao_vale(self):
        outra = EdicaoCoin.objects.create(numero=10, ano=2031, tema='T', boas_vindas='x', ativa=False)
        t = TrilhaCoin.objects.create(edicao=outra, nome='X', tema='x')
        s = SessaoCoin(dia=self.d, horario=time(9), trilha=t, titulo='S')
        with self.assertRaises(Exception):
            s.full_clean()


class PaginaCoinTests(TestCase):
    """A migração 0027 cria a 1ª edição; a página deve mostrar esse conteúdo."""

    def test_pagina_com_a_1a_edicao(self):
        r = self.client.get(reverse('coin_page'))
        self.assertEqual(r.status_code, 200)
        html = r.content.decode()
        self.assertIn('1ª edição · 11 a 13 de novembro de 2026', html)
        self.assertIn('Três dias, duas trilhas', html)
        self.assertIn('Aplicando IA na saúde', html)
        self.assertIn('Qua · 11/11', html)
        self.assertIn('--cols: 2', html)                  # dia 2 tem trilhas paralelas
        self.assertIn('coin-agenda__span', html)          # coffee break do dia 2 ocupa a linha toda
        self.assertIn('<strong>CognitoIn 2026</strong>', html)
        self.assertIn('Dia 03', html)                     # rodapé: Unidade Morato só no dia 3
        self.assertIn('Siemens Healthineers e ao Google Cloud', html)

    def test_mudancas_no_admin_aparecem_na_pagina(self):
        ed = EdicaoCoin.objects.get(ativa=True)
        ed.tema = 'Um tema novo'
        ed.save()
        AgradecimentoCoin.objects.filter(edicao=ed).update(texto='Obrigado a todos')
        ObjetivoCoin.objects.create(edicao=ed, titulo='Quarto objetivo', texto='x', ordem=9)
        html = self.client.get(reverse('coin_page')).content.decode()
        self.assertIn('Um tema novo', html)
        self.assertIn('Obrigado a todos', html)
        self.assertIn('Quarto objetivo', html)
        self.assertIn('>04<', html)

    def test_um_dia_so_sem_abas(self):
        ed = EdicaoCoin.objects.get(ativa=True)
        ed.dias.exclude(data=date(2026, 11, 11)).delete()
        html = self.client.get(reverse('coin_page')).content.decode()
        self.assertNotIn('role="tablist"', html)
        self.assertIn('11 de novembro de 2026', html)
        self.assertIn('Um dia, duas trilhas', html)

    def test_sem_edicao_a_pagina_ainda_abre(self):
        EdicaoCoin.objects.all().delete()
        r = self.client.get(reverse('coin_page'))
        self.assertEqual(r.status_code, 200)


class AdminCoinTests(TestCase):
    def setUp(self):
        user = get_user_model().objects.create_superuser('admin', 'admin@example.com', 'x')
        self.client.force_login(user)

    def test_telas_do_admin_abrem(self):
        ed = EdicaoCoin.objects.get(ativa=True)
        dia = ed.dias.first()
        for url in [
            reverse('admin:core_edicaocoin_change', args=[ed.pk]),
            reverse('admin:core_edicaocoin_add'),
            reverse('admin:core_diacoin_change', args=[dia.pk]),
            reverse('admin:core_diacoin_add'),
            reverse('admin:core_localcoin_changelist'),
        ]:
            self.assertEqual(self.client.get(url).status_code, 200, url)

    def test_agenda_do_dia_so_oferece_trilhas_da_edicao(self):
        ed = EdicaoCoin.objects.get(ativa=True)
        outra = EdicaoCoin.objects.create(numero=2, ano=2027, tema='T', boas_vindas='x', ativa=False)
        TrilhaCoin.objects.create(edicao=outra, nome='Trilha de outra edição', tema='x')
        html = self.client.get(reverse('admin:core_diacoin_change', args=[ed.dias.first().pk])).content.decode()
        self.assertIn('Trilha 1 · Med', html)
        self.assertNotIn('Trilha de outra edição', html)


class OrganogramaTests(TestCase):
    """O organograma da página Gestão sai dos Team members marcados para ele."""

    def setUp(self):
        from .models import TeamMember
        M = TeamMember.objects.create
        self.pres = M(name='Pessoa Presidente', role='Presidente', in_org_chart=True, order=0)
        self.mkt = M(name='Pessoa Marketing', role='Diretora de Marketing', in_org_chart=True, reports_to=self.pres, order=1)
        self.proj = M(name='Pessoa Projetos', role='Diretora de Projetos', in_org_chart=True, reports_to=self.pres, order=2)
        self.coord = M(name='Pessoa Coordenação', role='Coordenação Acadêmica', in_org_chart=True, reports_to=self.proj, order=3)
        self.membro = M(name='Pessoa Membro', role='Membro', order=4)

    def test_arvore(self):
        from .views import _organograma
        topo = _organograma()
        self.assertEqual([c.name for c in topo], ['Pessoa Presidente'])
        self.assertEqual([c.role for c in topo[0].filhos], ['Diretora de Marketing', 'Diretora de Projetos'])
        self.assertEqual([c.role for c in topo[0].filhos[1].filhos], ['Coordenação Acadêmica'])

    def test_pagina_gestao(self):
        html = self.client.get(reverse('gestao')).content.decode()
        self.assertIn('org-tree', html)
        self.assertIn('Coordenação Acadêmica', html)
        self.assertIn('>PP<', html)                       # sem foto: iniciais
        # o membro comum aparece no carrossel, mas não no organograma
        arvore = html[html.index('org-tree'):html.index('/ORGANOGRAMA')]
        self.assertNotIn('Pessoa Membro', arvore)

    def test_sem_ninguem_marcado_o_organograma_some(self):
        from .models import TeamMember
        TeamMember.objects.update(in_org_chart=False)
        html = self.client.get(reverse('gestao')).content.decode()
        self.assertNotIn('org-tree', html)

    def test_quem_sai_do_organograma_leva_o_subordinado_para_o_topo(self):
        self.proj.in_org_chart = False
        self.proj.save()
        from .views import _organograma
        self.assertEqual([c.role for c in _organograma()], ['Presidente', 'Coordenação Acadêmica'])

    def test_nao_pode_responder_a_subordinado(self):
        from django.core.exceptions import ValidationError
        self.pres.reports_to = self.coord
        with self.assertRaises(ValidationError):
            self.pres.full_clean()

    def test_admin_dos_membros_abre(self):
        user = get_user_model().objects.create_superuser('adm', 'adm@example.com', 'x')
        self.client.force_login(user)
        self.assertEqual(self.client.get(reverse('admin:core_teammember_changelist')).status_code, 200)
        self.assertEqual(self.client.get(reverse('admin:core_teammember_change', args=[self.coord.pk])).status_code, 200)
