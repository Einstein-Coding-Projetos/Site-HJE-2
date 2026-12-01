"""Sem efeito. Antes esta migração cadastrava nomes da gestão direto no
código; o organograma agora usa os Team members do admin (ver 0030)."""
from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0028_organograma_gestao'),
    ]

    operations = []
