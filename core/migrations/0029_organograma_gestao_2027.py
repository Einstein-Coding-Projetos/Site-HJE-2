"""Cadastra o organograma da nova gestão, que antes era fixo no template.

Estrutura nova: sem vice-presidência e sem diretoria do Código Social;
a coordenação acadêmica responde à diretoria de projetos. Fotos, telefones,
o sobrenome da diretora de RH e o nome da coordenação acadêmica ficam para
preencher pelo admin (Organograma da gestão)."""
from django.db import migrations


def criar_organograma(apps, schema_editor):
    CargoGestao = apps.get_model('core', 'CargoGestao')
    if CargoGestao.objects.exists():
        return
    presidencia = CargoGestao.objects.create(cargo='Presidente', nome='Helena Carneiro', ordem=0)
    diretorias = [
        ('Diretora de Marketing', 'Ana Beatriz Pampalon'),
        ('Diretora de RH', 'Isabelle'),
        ('Diretora Administrativa', 'Anitta Greenberg'),
        ('Diretora de Projetos', 'Joana Mascarenhas'),
    ]
    criados = {}
    for i, (cargo, nome) in enumerate(diretorias):
        criados[cargo] = CargoGestao.objects.create(cargo=cargo, nome=nome, superior=presidencia, ordem=i)
    CargoGestao.objects.create(cargo='Coordenação Acadêmica', nome='', superior=criados['Diretora de Projetos'], ordem=0)


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0028_organograma_gestao'),
    ]

    operations = [
        migrations.RunPython(criar_organograma, migrations.RunPython.noop),
    ]
