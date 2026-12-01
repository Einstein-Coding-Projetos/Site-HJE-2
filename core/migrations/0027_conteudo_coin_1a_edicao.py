"""Preenche a 1ª edição da CognitoIn com o conteúdo que antes estava fixo
no template, para a página continuar igual depois do migrate. Daqui em
diante tudo isso é editado pelo admin (Edições CoIn, Dias da programação,
Locais CoIn)."""
from datetime import date, time

from django.db import migrations


def criar_1a_edicao(apps, schema_editor):
    EdicaoCoin = apps.get_model('core', 'EdicaoCoin')
    if EdicaoCoin.objects.exists():
        return
    ObjetivoCoin = apps.get_model('core', 'ObjetivoCoin')
    TrilhaCoin = apps.get_model('core', 'TrilhaCoin')
    LocalCoin = apps.get_model('core', 'LocalCoin')
    DiaCoin = apps.get_model('core', 'DiaCoin')
    SessaoCoin = apps.get_model('core', 'SessaoCoin')
    AgradecimentoCoin = apps.get_model('core', 'AgradecimentoCoin')

    ed = EdicaoCoin.objects.create(
        numero=1,
        ano=2026,
        ativa=True,
        tema='O futuro da saúde é cooperativo e inteligente',
        subtitulo='Semana da Inteligência Artificial aplicada à saúde',
        boas_vindas=('A **CognitoIn 2026** reúne profissionais e estudantes das diversas áreas da saúde, '
                     'de forma **interdisciplinar e cooperativa**, para criar soluções tecnológicas '
                     'para os desafios da saúde.'),
        objetivos_intro=('Apresentar o desenvolvimento da inteligência artificial na saúde, '
                         'suas aplicações atuais e as implicações de seu uso.'),
        programacao_resumo='',
        programacao_nota='Coffee break incluso nos três dias · Trilhas paralelas no segundo dia',
        realizacao='HJE + InovaBio',
        proximas_edicoes=(
            'A CognitoIn nasce com o propósito de se consolidar, a cada edição, como um espaço '
            'de diálogo entre saúde e tecnologia.\n\n'
            'Uma iniciativa que aproxima pessoas, conecta conhecimentos e abre caminhos para um '
            'futuro em que a tecnologia potencializa o cuidado em saúde.'),
        comunidade_itens='Avisos, Comunicados, Atividades interativas, Horários',
        link_comunidade='',
        instagram='https://www.instagram.com/cognitoin2026/',
        email_contato='healthtechjr.einstein@gmail.com',
    )

    for i, (titulo, texto) in enumerate([
        ('Desenvolvimento', 'Dados, modelos e ferramentas envolvidos na construção de soluções de IA para a saúde.'),
        ('Aplicação', 'Uso da IA na prática clínica, do diagnóstico por imagem à rotina hospitalar.'),
        ('Perspectivas', 'Implicações do uso e novas frentes de aplicação, dentro e fora do ambiente clínico.'),
    ]):
        ObjetivoCoin.objects.create(edicao=ed, titulo=titulo, texto=texto, ordem=i)

    med = TrilhaCoin.objects.create(
        edicao=ed, ordem=0, nome='Trilha 1 · Med', tema='Aplicando IA na saúde',
        pergunta='Como a inteligência artificial está transformando a prática médica?',
        descricao=('Diagnóstico por imagem, rotina hospitalar e tecnologias de ponta: '
                   'aplicações da IA no ambiente clínico.'))
    eng = TrilhaCoin.objects.create(
        edicao=ed, ordem=1, nome='Trilha 2 · Eng', tema='Construindo IA para a saúde',
        pergunta='O que é necessário para desenvolver uma inteligência artificial aplicada à saúde?',
        descricao=('Redes neurais, machine learning e a base matemática e computacional '
                   'para o desenvolvimento de soluções em saúde.'))

    cep = LocalCoin.objects.create(
        nome='Centro de Ensino e Pesquisa Albert Einstein', nome_curto='CEP · Morumbi',
        endereco='R. Comendador Elias Jafet, 755 · Morumbi')
    morato = LocalCoin.objects.create(nome='Unidade Morato', nome_curto='Unidade Morato')

    d1 = DiaCoin.objects.create(edicao=ed, data=date(2026, 11, 11), titulo='Abertura e fundamentos',
                                inicio=time(19), fim=time(22), local=cep)
    d2 = DiaCoin.objects.create(edicao=ed, data=date(2026, 11, 12), titulo='Ferramentas de IA na prática',
                                inicio=time(19), fim=time(22), local=cep)
    d3 = DiaCoin.objects.create(edicao=ed, data=date(2026, 11, 13), titulo='Construindo uma IA para a saúde',
                                inicio=time(18), fim=time(21), local=morato)

    agenda = [
        (d1, time(19, 0), None, 'Abertura', 'HealthTech Júnior Einstein', 'normal'),
        (d1, time(19, 15), None, 'Prof. Dr. Edson Amaro Jr.', 'Diretor Global de Tecnologias Avançadas para Equidade', 'normal'),
        (d1, time(20, 15), None, 'Coffee break', '', 'intervalo'),
        (d1, time(20, 30), None, 'Siemens Healthineers', 'AXIS, a IA da Siemens', 'normal'),
        (d1, time(21, 15), None, 'Dra. Mara Huffenbaecher', 'IA na prática clínica', 'normal'),

        (d2, time(19, 0), med, 'Gabriel Gomide', 'IA em tumores cerebrais', 'normal'),
        (d2, time(19, 0), eng, 'Wellington Araujo Nogueira', 'Do prontuário ao agente', 'normal'),
        (d2, time(20, 0), med, 'Henrique Min Ho Lee', 'IA na rotina hospitalar', 'normal'),
        (d2, time(20, 0), eng, 'Renata Prôa', 'Estratégia de IA na saúde', 'normal'),
        (d2, time(20, 45), None, 'Coffee break', '', 'intervalo'),
        (d2, time(21, 0), med, 'Telepatia', 'Startup feita para médicos', 'normal'),
        (d2, time(21, 0), eng, 'Telepatia', 'Criando um produto de IA · com Danilo Assis Botaro', 'normal'),

        (d3, time(18, 0), None, 'Deyvid Amgarten', 'Palestra e sessão de perguntas', 'normal'),
        (d3, time(18, 45), None, 'Coffee break', '', 'intervalo'),
        (d3, time(19, 0), None, 'Workshop Google Cloud', 'Atividade prática conduzida por Nathaly Azevedo', 'destaque'),
        (d3, time(20, 15), None, 'Encerramento', '', 'normal'),
    ]
    for dia, h, trilha, titulo, descricao, tipo in agenda:
        SessaoCoin.objects.create(dia=dia, horario=h, trilha=trilha, titulo=titulo, descricao=descricao, tipo=tipo)

    for i, (titulo, texto) in enumerate([
        ('Palestrantes e convidados', 'Aos palestrantes, à Siemens Healthineers e ao Google Cloud, pela contribuição a esta edição.'),
        ('Participantes', 'A todos os participantes, que tornam esta primeira edição possível.'),
    ]):
        AgradecimentoCoin.objects.create(edicao=ed, titulo=titulo, texto=texto, ordem=i)


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0026_conteudo_coin'),
    ]

    operations = [
        # ao desfazer, as tabelas somem junto com a 0026; aqui não há o que desfazer
        migrations.RunPython(criar_1a_edicao, migrations.RunPython.noop),
    ]
