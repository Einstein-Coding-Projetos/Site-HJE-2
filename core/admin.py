from django.contrib import admin
from .models import PalestranteCoin, PatrocinadorCoin, HackathonCoin
from .models import EdicaoCoin, ObjetivoCoin, TrilhaCoin, LocalCoin, DiaCoin, SessaoCoin, AgradecimentoCoin
from .models import News, Project, CodigoSocialCard, HealthcareJuniorCard, Product, TeamMember, Eventos, CodigoSocialFoto
from django import forms
from django.db import models

@admin.register(News)
class NewsAdmin(admin.ModelAdmin):
    list_display = ('title', 'created_at', 'is_featured')
    search_fields = ('title', 'summary')

@admin.register(Project)
class ProjectAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('title', 'summary')

@admin.register(CodigoSocialCard)
class CodigoSocialCardAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'is_active', 'created_at')
    list_filter = ('status', 'is_active')
    search_fields = ('title', 'description')

@admin.register(HealthcareJuniorCard)
class HealthcareJuniorCardAdmin(admin.ModelAdmin):
    list_display = ('title', 'status', 'is_active', 'created_at')
    list_filter = ('status', 'is_active')
    search_fields = ('title', 'description')
    
@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('title', 'price', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('title', 'description')

@admin.register(TeamMember)
class TeamMemberAdmin(admin.ModelAdmin):
    list_display = ('name', 'role', 'order', 'in_org_chart', 'reports_to')
    list_editable = ('order', 'in_org_chart')
    list_filter = ('in_org_chart',)
    search_fields = ('name', 'role')
    ordering = ('order',)
    fieldsets = (
        (None, {'fields': ('name', 'role', 'photo', 'linkedin', 'github', 'order')}),
        ('Organograma da página Gestão', {
            'fields': ('in_org_chart', 'reports_to', 'phone'),
            'description': 'Marque "Aparece no organograma" para a diretoria. Em "Responde a", '
                           'escolha o superior (ex.: diretores respondem à presidência; a '
                           'coordenação acadêmica responde à diretoria de projetos).',
        }),
    )
    
class EventoAdminForm(forms.ModelForm):
    class Meta:
        model = Eventos
        fields = '__all__'

    def clean_summary(self):
        summary = self.cleaned_data.get('summary')
        if len(summary) > 550:
            raise forms.ValidationError("O resumo deve ter no máximo 550 caracteres.")
        return summary
    
@admin.register(Eventos)
class EventosAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'is_featured', 'created_at');
    list_filter = ('is_active', 'is_featured');
    search_fields = ('title', 'description');
    list_editable = ('is_active', 'is_featured');
    ordering = ('-created_at',);
    form = EventoAdminForm
    list_display = ('title', 'is_active', 'is_featured', 'created_at')
    
admin.site.register(CodigoSocialFoto)

@admin.register(PalestranteCoin)
class PalestranteCoinAdmin(admin.ModelAdmin):
    list_display = ('nome', 'cargo', 'dia_apresentacao', 'ordem')
    list_editable = ('ordem',)
    search_fields = ('nome', 'cargo')

@admin.register(PatrocinadorCoin)
class PatrocinadorCoinAdmin(admin.ModelAdmin):
    list_display = ('nome', 'ordem')
    list_editable = ('ordem',)
    search_fields = ('nome',)

@admin.register(HackathonCoin)
class HackathonCoinAdmin(admin.ModelAdmin):
    list_display = ('title', 'is_active', 'created_at')
    list_filter = ('is_active',)
    search_fields = ('title', 'summary')


# ===================== CognitoIn: conteúdo da página =====================
# Na edição ficam os textos, objetivos, trilhas, dias e agradecimentos.
# A agenda (horários) de cada dia é editada na página do próprio dia:
# clique no lápis ao lado do dia, na lista de dias da edição.

# campos curtos mais largos e caixas de texto mais baixas nas telas da CoIn
CAMPOS_COIN = {
    models.CharField: {'widget': forms.TextInput(attrs={'size': 70})},
    models.TextField: {'widget': forms.Textarea(attrs={'rows': 3, 'cols': 70})},
}

class ObjetivoCoinInline(admin.TabularInline):
    model = ObjetivoCoin
    formfield_overrides = CAMPOS_COIN
    extra = 0
    fields = ('ordem', 'titulo', 'texto')


class TrilhaCoinInline(admin.StackedInline):
    model = TrilhaCoin
    formfield_overrides = CAMPOS_COIN
    extra = 0
    fields = (('nome', 'ordem'), 'tema', 'pergunta', 'descricao')


class DiaCoinInline(admin.TabularInline):
    model = DiaCoin
    extra = 0
    fields = ('data', 'titulo', 'inicio', 'fim', 'local', 'sala')
    show_change_link = True
    verbose_name_plural = "Dias da programação (depois de salvar, clique no lápis para editar a agenda do dia)"


class AgradecimentoCoinInline(admin.TabularInline):
    model = AgradecimentoCoin
    formfield_overrides = CAMPOS_COIN
    extra = 0
    fields = ('ordem', 'titulo', 'texto')


@admin.register(EdicaoCoin)
class EdicaoCoinAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'tema', 'ativa')
    formfield_overrides = CAMPOS_COIN
    list_filter = ('ativa',)
    fieldsets = (
        ('Edição', {'fields': (('numero', 'ano', 'ativa'), 'tema', 'subtitulo')}),
        ('Textos da página', {'fields': ('boas_vindas', 'objetivos_intro', 'programacao_resumo',
                                          'programacao_nota', 'realizacao', 'proximas_edicoes')}),
        ('Comunidade e contato', {'fields': ('link_comunidade', 'comunidade_itens', 'instagram', 'email_contato')}),
    )
    inlines = (ObjetivoCoinInline, TrilhaCoinInline, DiaCoinInline, AgradecimentoCoinInline)


class SessaoCoinInline(admin.TabularInline):
    model = SessaoCoin
    extra = 1
    fields = ('horario', 'trilha', 'titulo', 'descricao', 'sala', 'tipo')

    def formfield_for_foreignkey(self, db_field, request, **kwargs):
        # só as trilhas da edição deste dia
        if db_field.name == 'trilha':
            dia = getattr(request, '_coin_dia', None)
            qs = TrilhaCoin.objects.select_related('edicao')
            kwargs['queryset'] = qs.filter(edicao=dia.edicao) if dia else qs
        return super().formfield_for_foreignkey(db_field, request, **kwargs)


@admin.register(DiaCoin)
class DiaCoinAdmin(admin.ModelAdmin):
    list_display = ('__str__', 'horario', 'local', 'edicao')
    list_filter = ('edicao',)
    fields = ('edicao', 'data', 'titulo', ('inicio', 'fim'), ('local', 'sala'))
    inlines = (SessaoCoinInline,)

    def get_form(self, request, obj=None, **kwargs):
        request._coin_dia = obj
        return super().get_form(request, obj, **kwargs)


@admin.register(LocalCoin)
class LocalCoinAdmin(admin.ModelAdmin):
    list_display = ('nome', 'nome_curto', 'endereco')
    search_fields = ('nome', 'nome_curto')
