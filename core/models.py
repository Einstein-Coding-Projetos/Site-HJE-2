import re

from django.core.exceptions import ValidationError
from django.db import models
from django.utils.html import escape
from django.utils.safestring import mark_safe
from PIL import Image, ImageOps

class News(models.Model):
    title = models.CharField("Título", max_length=201)
    summary = models.TextField("Resumo", max_length=500)
    content = models.TextField("Conteúdo completo")
    image = models.ImageField("Imagem", upload_to='news/', blank=True, null=True)
    is_featured = models.BooleanField("Destaque na Home", default=False)
    
    external_link = models.URLField(
        "Link externo", 
        blank=True, 
        null=True,
        help_text="Link externo relacionado à notícia (opcional)"
    )
    
    created_at = models.DateTimeField("Data de criação", auto_now_add=True)
    updated_at = models.DateTimeField("Última atualização", auto_now=True)

    class Meta:
        verbose_name = "Notícia"
        verbose_name_plural = "Notícias"
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class Project(models.Model):
    title = models.CharField("Título", max_length=200)
    summary = models.TextField("Resumo")
    image = models.ImageField("Imagem", upload_to='projects/', blank=True, null=True)
    link = models.URLField("Link do Projeto", blank=True, null=True)
    created_at = models.DateTimeField("Data de criação", auto_now_add=True)
    is_active = models.BooleanField("Ativo", default=True)
    is_featured = models.BooleanField("Destaque na Home", default=False)

    class Meta:
        verbose_name = "Projeto"
        verbose_name_plural = "Projetos"
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class CodigoSocialCard(models.Model):
    STATUS_CHOICES = [
        ('aberto', 'Processo Seletivo Aberto'),
        ('fechado', 'Processo Seletivo Fechado'),
    ]

    title = models.CharField("Título", max_length=100)
    description = models.TextField("Descrição")
    status = models.CharField(
        "Status",
        max_length=10,
        choices=STATUS_CHOICES,
        default='fechado'
    )

    form_link = models.URLField(
        "Link do formulário (Microsoft Forms)",
        blank=True,
        null=True
    )

    opening_date = models.CharField(
        "Data de abertura",
        max_length=50,
        blank=True,
        null=True
    )

    is_active = models.BooleanField("Ativo", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Card do Código Social"
        verbose_name_plural = "Cards do Código Social"
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class HealthcareJuniorCard(models.Model):
    STATUS_CHOICES = [
        ('aberto', 'Processo Seletivo Aberto'),
        ('fechado', 'Processo Seletivo Fechado'),
    ]

    title = models.CharField("Título", max_length=100)
    description = models.TextField("Descrição")
    status = models.CharField(
        "Status",
        max_length=10,
        choices=STATUS_CHOICES,
        default='fechado'
    )

    form_link = models.URLField(
        "Link do formulário (Microsoft Forms)",
        blank=True,
        null=True
    )

    opening_date = models.CharField(
        "Data de abertura",
        max_length=50,
        blank=True,
        null=True
    )

    is_active = models.BooleanField("Ativo", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Card da Healthcare Júnior Einstein"
        verbose_name_plural = "Cards da Healthcare Júnior Einstein"
        ordering = ['-created_at']

    def __str__(self):
        return self.title
    
class Product(models.Model):
    title = models.CharField("Nome do produto", max_length=120)
    description = models.TextField("Descrição")
    price = models.DecimalField(
        "Preço",
        max_digits=8,
        decimal_places=2,
        blank=True,   
        null=True     
    )
    
    image = models.ImageField(
        "Imagem do produto",
        upload_to="products/",
        blank=True,
        null=True
    )

    link = models.URLField(
        "Link externo (opcional)",
        blank=True,
        null=True,
        help_text="Link para pagamento, WhatsApp, etc."
    )

    is_active = models.BooleanField("Ativo", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Produto"
        verbose_name_plural = "Produtos"
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class TeamMember(models.Model):

    name = models.CharField(max_length=100)
    role = models.CharField(max_length=100)
    photo = models.ImageField(upload_to='team/', blank=True, null=True)

    linkedin = models.URLField(blank=True, null=True)
    github = models.URLField(blank=True, null=True)

    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return self.name
        
class CargoGestao(models.Model):
    """Um quadro do organograma da página Gestão. A hierarquia vem do campo
    "Responde a": quem não responde a ninguém fica no topo."""
    cargo = models.CharField("Cargo", max_length=100, help_text='Ex.: "Diretora de Projetos"')
    nome = models.CharField("Nome", max_length=100, blank=True, help_text='Em branco, aparece "A definir".')
    telefone = models.CharField("Telefone", max_length=30, blank=True)
    foto = models.ImageField("Foto", upload_to='gestao/', blank=True, null=True)
    superior = models.ForeignKey(
        'self', on_delete=models.SET_NULL, null=True, blank=True, related_name='subordinados',
        verbose_name="Responde a", help_text="Deixe em branco para o topo do organograma (presidência).")
    ordem = models.PositiveSmallIntegerField("Ordem", default=0, help_text="Ordem da esquerda para a direita entre quem responde à mesma pessoa.")
    ativo = models.BooleanField("Exibir no organograma", default=True)

    class Meta:
        verbose_name = "Cargo do organograma"
        verbose_name_plural = "Organograma da gestão"
        ordering = ['ordem', 'id']

    def __str__(self):
        return f"{self.cargo} · {self.nome or 'A definir'}"

    @property
    def iniciais(self):
        partes = self.nome.split()
        if not partes:
            return '?'
        return (partes[0][0] + (partes[-1][0] if len(partes) > 1 else '')).upper()

    def clean(self):
        # impede ciclos: ninguém pode responder a si mesmo nem a um subordinado seu
        chefe = self.superior
        while chefe is not None:
            if self.pk and chefe.pk == self.pk:
                raise ValidationError({'superior': "Esse cargo não pode responder a ele mesmo nem a um subordinado dele."})
            chefe = chefe.superior

class Eventos(models.Model):
    title = models.CharField("Título", max_length=200)
    summary = models.TextField("Resumo", max_length=550)
    image = models.ImageField("Imagem", upload_to='projects/', blank=True, null=True)
    link = models.URLField("Link do site do Evento", blank=True, null=True)
    created_at = models.DateTimeField("Data de criação", auto_now_add=True)
    is_active = models.BooleanField("Ativo", default=True)
    is_featured = models.BooleanField("Destaque na Home", default=False)

    class Meta:
        verbose_name = "Evento"
        verbose_name_plural = "Eventos"
        ordering = ['-created_at']

    def __str__(self):
        return self.title

class CodigoSocialFoto(models.Model):

    foto = models.ImageField(upload_to='codigo_social/')
    legenda = models.CharField(max_length=200, blank=True)

    ordem = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['ordem']

    def __str__(self):
        return self.legenda or "Foto Código Social"


class PalestranteCoin(models.Model):
    nome = models.CharField(max_length=150)
    cargo = models.CharField(max_length=150)
    dia_apresentacao = models.IntegerField(help_text="Número do dia na programação: 1 = primeiro dia, 2 = segundo dia, etc.")
    foto = models.ImageField(upload_to='coin/palestrantes/', blank=True, null=True)
    ordem = models.IntegerField(default=0)
    description = models.TextField("Descrição", default='')


    class Meta:
        verbose_name = "Palestrante CoIn"
        verbose_name_plural = "Palestrantes CoIn"

    def __str__(self):
        return f"{self.nome} - Dia {self.dia_apresentacao}"

class PatrocinadorCoin(models.Model):
    nome = models.CharField(max_length=150)
    logo = models.ImageField(upload_to='coin/patrocinadores/')
    site_url = models.URLField(blank=True, null=True)
    ordem = models.IntegerField(default=0)

    class Meta:
        verbose_name = "Patrocinador CoIn"
        verbose_name_plural = "Patrocinadores CoIn"

    def __str__(self):
        return self.nome

class HackathonCoin(models.Model):
    title = models.CharField("Título", max_length=200)
    summary = models.TextField("Resumo", max_length=550)
    image = models.ImageField("Imagem", upload_to='hackathon/', blank=True, null=True)
    link = models.URLField("Link do site do Hackathon", blank=True, null=True)
    created_at = models.DateTimeField("Data de criação", auto_now_add=True)
    is_active = models.BooleanField("Ativo", default=True)

    class Meta:
        verbose_name = "Hackathon CoIn"
        verbose_name_plural = "Hackathons CoIn"
        ordering = ['-created_at']

    def __str__(self):
        return self.title


# =====================================================================
# CognitoIn (CoIn): conteúdo da página do evento editável pelo admin.
# Uma edição reúne textos, objetivos, trilhas, dias (com a agenda de cada
# dia) e agradecimentos. O site mostra a edição ativa mais recente.
# =====================================================================

DIAS_SEMANA = ['Segunda', 'Terça', 'Quarta', 'Quinta', 'Sexta', 'Sábado', 'Domingo']
MESES = ['janeiro', 'fevereiro', 'março', 'abril', 'maio', 'junho', 'julho',
         'agosto', 'setembro', 'outubro', 'novembro', 'dezembro']
NUMEROS_M = ['zero', 'um', 'dois', 'três', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove', 'dez']
NUMEROS_F = ['zero', 'uma', 'duas', 'três', 'quatro', 'cinco', 'seis', 'sete', 'oito', 'nove', 'dez']


def hora_curta(t):
    """19:00 -> "19h"; 19:30 -> "19h30"."""
    return f"{t.hour}h" if t.minute == 0 else f"{t.hour}h{t.minute:02d}"


def contagem(n, singular, plural, feminino=False):
    """(3, 'dia', 'dias') -> "três dias"; acima de dez usa algarismos."""
    nomes = NUMEROS_F if feminino else NUMEROS_M
    numero = nomes[n] if n <= 10 else str(n)
    return f"{numero} {singular if n == 1 else plural}"


class EdicaoCoin(models.Model):
    numero = models.PositiveSmallIntegerField("Número da edição", default=1, help_text="1 para a 1ª edição, 2 para a 2ª, etc.")
    ano = models.PositiveSmallIntegerField("Ano", default=2026)
    ativa = models.BooleanField(
        "Exibir no site", default=True,
        help_text="Só uma edição aparece no site. Ao marcar esta, as outras são desmarcadas.")

    tema = models.CharField("Tema", max_length=200, help_text="Aparece no topo da página e na frase grande que acende com a rolagem.")
    subtitulo = models.CharField("Subtítulo", max_length=200, default="Semana da Inteligência Artificial aplicada à saúde")
    boas_vindas = models.TextField(
        "Texto de boas-vindas",
        help_text="Coloque entre **asteriscos duplos** o que deve ficar em destaque. Ex.: a **CognitoIn 2026** reúne…")
    objetivos_intro = models.TextField("Introdução dos objetivos", blank=True)
    programacao_resumo = models.CharField(
        "Resumo da programação", max_length=120, blank=True,
        help_text='Deixe em branco para gerar sozinho a partir dos dias e trilhas (ex.: "Três dias, duas trilhas").')
    programacao_nota = models.CharField(
        "Observação da programação", max_length=200, blank=True,
        help_text='Aparece abaixo dos dias. Ex.: "Coffee break incluso nos três dias".')
    realizacao = models.CharField("Realização", max_length=120, default="HJE + InovaBio")
    proximas_edicoes = models.TextField("Texto \"Próximas edições\"", blank=True, help_text="Separe os parágrafos com uma linha em branco.")

    comunidade_itens = models.CharField(
        "O que tem no grupo da comunidade", max_length=200, blank=True,
        help_text="Separe por vírgulas. Ex.: Avisos, Comunicados, Horários")
    link_comunidade = models.URLField(
        "Convite do grupo no WhatsApp", blank=True,
        help_text="Link https://chat.whatsapp.com/… . Em branco, o botão mostra \"Link do grupo em breve\".")
    instagram = models.URLField("Instagram", blank=True)
    email_contato = models.EmailField("E-mail de contato", blank=True, help_text="Usado no rodapé e no botão \"Seja um patrocinador\".")

    class Meta:
        verbose_name = "Edição CoIn"
        verbose_name_plural = "Edições CoIn"
        ordering = ['-ano', '-numero']

    def __str__(self):
        return f"{self.numero}ª edição · {self.ano}"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if self.ativa:
            EdicaoCoin.objects.exclude(pk=self.pk).filter(ativa=True).update(ativa=False)

    @property
    def boas_vindas_html(self):
        texto = escape(self.boas_vindas)
        return mark_safe(re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', texto))

    @property
    def lista_comunidade(self):
        return [i.strip() for i in self.comunidade_itens.split(',') if i.strip()]

    @property
    def instagram_usuario(self):
        """https://www.instagram.com/cognitoin2026/ -> "@cognitoin2026"."""
        nome = self.instagram.rstrip('/').rsplit('/', 1)[-1]
        return f"@{nome}" if nome else ''

    @property
    def periodo(self):
        """Datas por extenso a partir dos dias: "11 a 13 de novembro de 2026"."""
        datas = sorted(d.data for d in self.dias.all())
        if not datas:
            return ''
        a, b = datas[0], datas[-1]
        if a == b:
            return f"{a.day} de {MESES[a.month - 1]} de {a.year}"
        if (a.month, a.year) == (b.month, b.year):
            return f"{a.day} a {b.day} de {MESES[b.month - 1]} de {b.year}"
        if a.year == b.year:
            return f"{a.day} de {MESES[a.month - 1]} a {b.day} de {MESES[b.month - 1]} de {b.year}"
        return f"{a.day} de {MESES[a.month - 1]} de {a.year} a {b.day} de {MESES[b.month - 1]} de {b.year}"

    @property
    def resumo_programacao(self):
        if self.programacao_resumo:
            return self.programacao_resumo
        partes = []
        n_dias = len(self.dias.all())
        n_trilhas = len(self.trilhas.all())
        if n_dias:
            partes.append(contagem(n_dias, 'dia', 'dias'))
        if n_trilhas:
            partes.append(contagem(n_trilhas, 'trilha', 'trilhas', feminino=True))
        return ', '.join(partes).capitalize()


class ObjetivoCoin(models.Model):
    edicao = models.ForeignKey(EdicaoCoin, on_delete=models.CASCADE, related_name='objetivos', verbose_name="Edição")
    titulo = models.CharField("Título", max_length=80)
    texto = models.TextField("Texto")
    ordem = models.PositiveSmallIntegerField("Ordem", default=0)

    class Meta:
        verbose_name = "Objetivo"
        verbose_name_plural = "Objetivos"
        ordering = ['ordem', 'id']

    def __str__(self):
        return self.titulo


class TrilhaCoin(models.Model):
    edicao = models.ForeignKey(EdicaoCoin, on_delete=models.CASCADE, related_name='trilhas', verbose_name="Edição")
    nome = models.CharField("Nome", max_length=80, help_text='Rótulo curto. Ex.: "Trilha 1 · Med"')
    tema = models.CharField("Tema", max_length=150, help_text='Título grande do cartão. Ex.: "Aplicando IA na saúde"')
    pergunta = models.CharField("Pergunta norteadora", max_length=250, blank=True)
    descricao = models.TextField("Descrição", blank=True)
    ordem = models.PositiveSmallIntegerField("Ordem", default=0)

    class Meta:
        verbose_name = "Trilha"
        verbose_name_plural = "Trilhas"
        ordering = ['ordem', 'id']

    def __str__(self):
        return self.nome


class LocalCoin(models.Model):
    nome = models.CharField("Nome completo", max_length=150, help_text='Ex.: "Centro de Ensino e Pesquisa Albert Einstein"')
    nome_curto = models.CharField("Nome curto", max_length=80, help_text='Aparece nos cartões dos dias. Ex.: "CEP · Morumbi"')
    endereco = models.CharField("Endereço", max_length=200, blank=True)
    link_mapa = models.URLField("Link do mapa", blank=True)

    class Meta:
        verbose_name = "Local CoIn"
        verbose_name_plural = "Locais CoIn"
        ordering = ['nome']

    def __str__(self):
        return self.nome


class DiaCoin(models.Model):
    edicao = models.ForeignKey(EdicaoCoin, on_delete=models.CASCADE, related_name='dias', verbose_name="Edição")
    data = models.DateField("Data")
    titulo = models.CharField("Título do dia", max_length=150, help_text='Ex.: "Abertura e fundamentos"')
    inicio = models.TimeField("Começa às")
    fim = models.TimeField("Termina às")
    local = models.ForeignKey(LocalCoin, on_delete=models.SET_NULL, null=True, blank=True, related_name='dias', verbose_name="Local")
    sala = models.CharField("Sala / auditório", max_length=120, blank=True)

    class Meta:
        verbose_name = "Dia da programação"
        verbose_name_plural = "Dias da programação"
        ordering = ['data', 'inicio']

    def __str__(self):
        return f"{self.data:%d/%m/%Y} · {self.titulo}"

    @property
    def dia_semana(self):
        return DIAS_SEMANA[self.data.weekday()]

    @property
    def dia_semana_curto(self):
        return self.dia_semana[:3]

    @property
    def data_curta(self):
        return f"{self.data:%d/%m}"

    @property
    def horario(self):
        return f"{hora_curta(self.inicio)} às {hora_curta(self.fim)}"

    @property
    def lugar(self):
        partes = [self.local.nome_curto] if self.local else []
        if self.sala:
            partes.append(self.sala)
        return ' · '.join(partes)


class SessaoCoin(models.Model):
    TIPOS = [
        ('normal', 'Palestra / atividade'),
        ('intervalo', 'Intervalo (coffee break)'),
        ('destaque', 'Destaque'),
    ]

    dia = models.ForeignKey(DiaCoin, on_delete=models.CASCADE, related_name='sessoes', verbose_name="Dia")
    horario = models.TimeField("Horário")
    trilha = models.ForeignKey(
        TrilhaCoin, on_delete=models.SET_NULL, null=True, blank=True, related_name='sessoes', verbose_name="Trilha",
        help_text="Deixe em branco se vale para todos (abertura, coffee break…).")
    titulo = models.CharField("Quem / o quê", max_length=150, help_text='Ex.: "Prof. Dr. Edson Amaro Jr." ou "Coffee break"')
    descricao = models.CharField("Detalhe", max_length=250, blank=True, help_text='Ex.: cargo do palestrante ou tema da fala')
    sala = models.CharField("Sala / auditório", max_length=120, blank=True, help_text="Só se for diferente da sala do dia.")
    tipo = models.CharField("Tipo", max_length=10, choices=TIPOS, default='normal')

    class Meta:
        verbose_name = "Sessão"
        verbose_name_plural = "Agenda do dia"
        ordering = ['horario', 'trilha__ordem', 'id']

    def __str__(self):
        return f"{hora_curta(self.horario)} · {self.titulo}"

    def clean(self):
        if self.trilha_id and self.dia_id and self.trilha.edicao_id != self.dia.edicao_id:
            raise ValidationError({'trilha': "Escolha uma trilha da mesma edição deste dia."})


class AgradecimentoCoin(models.Model):
    edicao = models.ForeignKey(EdicaoCoin, on_delete=models.CASCADE, related_name='agradecimentos', verbose_name="Edição")
    titulo = models.CharField("Para quem", max_length=100, help_text='Ex.: "Palestrantes e convidados"')
    texto = models.TextField("Texto")
    ordem = models.PositiveSmallIntegerField("Ordem", default=0)

    class Meta:
        verbose_name = "Agradecimento"
        verbose_name_plural = "Agradecimentos"
        ordering = ['ordem', 'id']

    def __str__(self):
        return self.titulo
