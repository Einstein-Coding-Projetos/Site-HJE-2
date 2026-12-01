from django.shortcuts import render, get_object_or_404
from .models import News, Project, CodigoSocialCard, HealthcareJuniorCard, Product, TeamMember, Eventos, CodigoSocialFoto, PalestranteCoin, PatrocinadorCoin, HackathonCoin, EdicaoCoin
from django.db.models import Q

def home(request):
    # Focando no "Pitch de Elevador" e Projetos, conforme solicitado.
    recent_projects = Project.objects.filter(is_active=True).order_by('-is_featured', '-created_at')[:3]
    featured_news = News.objects.filter(is_featured=True).order_by('-created_at')[:3]
    eventos = Eventos.objects.filter(
        is_active=True,
        is_featured=True
    ).order_by('-created_at')[:3]
    
    return render(request, 'home.html', {
        'recent_projects': recent_projects,
        'featured_news': featured_news,
        'eventos': eventos,
    })

def sobre_nos(request):
    # Se quiser passar os cards da Healthcare também (mesmo que não exiba no layout "breve"), 
    # eles estão disponíveis aqui:
    healthcare_cards = HealthcareJuniorCard.objects.filter(is_active=True)
    return render(request, 'sobre_nos.html', {
        'healthcare_cards': healthcare_cards,
    })

def servicos(request):
    return render(request, 'servicos.html')

def news_detail(request, id):
    news = get_object_or_404(News, id=id)
    return render(request, 'news_detail.html', {'news': news})

def projetos(request):
    projects = Project.objects.filter(is_active=True).order_by('-is_featured', '-created_at')
    query = request.GET.get('q')
    if query:
        projects = projects.filter(
            Q(title__icontains=query) |
            Q(summary__icontains=query)
        )
    return render(request, 'projetos.html', {'projects': projects})

def noticias(request):
    noticias_list = News.objects.all()

    query = request.GET.get('q')
    if query:
        noticias_list = noticias_list.filter(
            Q(title__icontains=query) |
            Q(content__icontains=query)
        )

    order = request.GET.get('order')

    if order == 'recentes':
        noticias_list = noticias_list.order_by('-created_at')

    elif order == 'antigas':
        noticias_list = noticias_list.order_by('created_at')

    else:
        noticias_list = noticias_list.order_by('-created_at')

    return render(request, 'noticias.html', {'noticias': noticias_list})

def codigo_loja(request):
    products = Product.objects.filter(is_active=True)
    return render(request, 'loja.html', {
        'products': products
    })


def _organograma():
    """Árvore do organograma a partir dos Team members marcados para ele:
    [membro com .filhos = [membro com .filhos…], …]. Quem não responde a
    ninguém marcado vai para o topo."""
    cargos = list(TeamMember.objects.filter(in_org_chart=True).order_by('order', 'id'))
    ids = {c.id for c in cargos}
    for c in cargos:
        c.filhos = []
    por_id = {c.id: c for c in cargos}
    topo = []
    for c in cargos:
        if c.reports_to_id in ids and c.reports_to_id != c.id:
            por_id[c.reports_to_id].filhos.append(c)
        else:
            topo.append(c)
    return topo


def gestao(request):
    members = TeamMember.objects.all()

    context = {
        'members': members,
        'organograma': _organograma(),
    }

    return render(request, 'gestao.html', context)

def codigo_social(request):
    # Agora puxa os cards ativos e as fotos
    cards = CodigoSocialCard.objects.filter(is_active=True)
    fotos = CodigoSocialFoto.objects.all()
    return render(request, "codigo_social.html", {
        "cards": cards,
        "fotos": fotos
    })

def _agenda_do_dia(dia, alt_trilha):
    """Organiza as sessões de um dia em linhas por horário.

    Se o dia tem sessões em duas ou mais trilhas, cada trilha vira uma coluna;
    o que não tem trilha (abertura, coffee break) ocupa a linha inteira.
    """
    sessoes = list(dia.sessoes.all())
    trilhas = []
    for s in sessoes:
        if s.trilha and s.trilha not in trilhas:
            trilhas.append(s.trilha)
    trilhas.sort(key=lambda t: (t.ordem, t.id))
    colunas = trilhas if len(trilhas) > 1 else []
    cols = [{'trilha': t, 'alt': alt_trilha.get(t.id, False)} for t in colunas]

    horarios = []
    for s in sessoes:
        if s.horario not in horarios:
            horarios.append(s.horario)

    linhas = []
    for h in horarios:
        do_horario = [s for s in sessoes if s.horario == h]
        gerais = [s for s in do_horario if not colunas or s.trilha is None]
        por_trilha = [s for s in do_horario if colunas and s.trilha is not None]
        grupos = []
        if gerais:
            grupos.append({'inteira': True, 'celulas': [{'sessoes': gerais, 'coluna': None}], 'sessoes': gerais})
        if por_trilha:
            # cada célula sabe a sua trilha: no celular a agenda vira lista e mostra o nome dela
            celulas = [{'sessoes': [s for s in por_trilha if s.trilha_id == c['trilha'].id], 'coluna': c} for c in cols]
            grupos.append({'inteira': False, 'celulas': celulas, 'sessoes': por_trilha})
        for g in grupos:
            tipos = {s.tipo for s in g['sessoes']}
            g['tipo'] = 'intervalo' if 'intervalo' in tipos else 'destaque' if 'destaque' in tipos else 'normal'
            g['horario'] = h
            linhas.append(g)

    return {
        'colunas': cols,
        'linhas': linhas,
    }


def _locais_do_rodape(dias):
    """Cada local com os dias em que é usado: [(local, "Dias 01 e 02"), …]."""
    locais = []
    for d in dias:
        if not d.local:
            continue
        for item in locais:
            if item['local'].id == d.local.id:
                item['numeros'].append(d.numero)
                break
        else:
            locais.append({'local': d.local, 'numeros': [d.numero]})
    for item in locais:
        nums = [f"{n:02d}" for n in item['numeros']]
        if len(nums) == len(dias):
            item['quando'] = ''
        elif len(nums) == 1:
            item['quando'] = f"Dia {nums[0]}"
        else:
            item['quando'] = "Dias " + ", ".join(nums[:-1]) + " e " + nums[-1]
    return locais


def coin_view(request):
    edicao = (EdicaoCoin.objects.filter(ativa=True)
              .prefetch_related('objetivos', 'trilhas', 'agradecimentos',
                                'dias__local', 'dias__sessoes__trilha')
              .first())

    palestrantes = PalestranteCoin.objects.all().order_by('dia_apresentacao', 'ordem')
    dias_evento = {}
    titulos = ('prof.', 'profa.', 'dr.', 'dra.')
    for p in palestrantes:
        # Iniciais para o cartão quando não há foto ("Prof. Dr. Edson Amaro Jr." -> "EJ")
        partes = [w for w in p.nome.split() if w.lower() not in titulos]
        p.iniciais = (partes[0][0] + partes[-1][0]).upper() if partes else ''
        if p.dia_apresentacao not in dias_evento:
            dias_evento[p.dia_apresentacao] = []
        dias_evento[p.dia_apresentacao].append(p)

    trilhas, dias, locais = [], [], []
    if edicao:
        trilhas = list(edicao.trilhas.all())
        # trilhas alternam entre violeta e azul, na ordem em que aparecem
        alt_trilha = {t.id: i % 2 == 1 for i, t in enumerate(trilhas)}
        for t in trilhas:
            t.alt = alt_trilha[t.id]
        dias = list(edicao.dias.all())
        for i, d in enumerate(dias, start=1):
            d.numero = i
            d.agenda = _agenda_do_dia(d, alt_trilha)
        locais = _locais_do_rodape(dias)

    context = {
        'edicao': edicao,
        'trilhas': trilhas,
        'dias': dias,
        'locais': locais,
        'dias_evento': dias_evento,
        'total_palestrantes': len(palestrantes),
        'patrocinadores': PatrocinadorCoin.objects.all().order_by('ordem'),
        'hackathons': HackathonCoin.objects.filter(is_active=True).order_by('-created_at'),
    }
    return render(request, 'coin.html', context)
