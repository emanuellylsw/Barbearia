"""Preenche o banco com dados de exemplo para ver todas as telas funcionando.

Uso:  python manage.py popular_demo

Pode rodar mais de uma vez: o que já existe não é duplicado.
Senha de todos os usuários criados: Barbearia@2026
"""
import io
from datetime import time, timedelta
from decimal import Decimal

from django.core.files.base import ContentFile
from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone
from PIL import Image, ImageDraw, ImageFont

from agendamentos.models import Usuario, Cliente, Barbeiro, Servico, Agendamento, Galeria

SENHA = 'Barbearia@2026'

BARBEIROS = [
    ('barbeiro1', 'Carlos Silva', '49900000001', 'CABELO'),
    ('barbeiro2', 'João Souza', '49900000002', 'BARBA'),
]
CLIENTES = [
    ('cliente1', '90000000001', 'Pedro Lima', '49911110001', 'pedro.demo@barbearia.com', 'ADULTO', 'MASCULINO'),
    ('cliente2', '90000000002', 'Ana Costa', '49911110002', 'ana.demo@barbearia.com', 'ADULTO', 'FEMININO'),
]
SERVICOS = [
    # tipo, duração (min), preço, ativo
    ('CABELO', 45, '40.00', True),
    ('BARBA', 30, '30.00', True),
    ('CABELO_SOBRANCELHA', 60, '55.00', True),
    ('DEPILACAO_NASAL', 15, '15.00', False),  # inativo: para o cenário de serviço indisponível
]
FOTOS = [
    # barbeiro, descrição, cor de fundo
    ('barbeiro1', 'Degradê navalhado', '#5a3d22'),
    ('barbeiro1', 'Corte social com risca', '#3d2b1a'),
    ('barbeiro2', 'Barba desenhada', '#2b2b2b'),
    ('barbeiro2', 'Barba e bigode alinhados', '#40301f'),
]


def gerar_imagem(texto, cor):
    """Cria uma imagem JPEG simples (fundo, moldura dourada e texto) para a galeria."""
    img = Image.new('RGB', (1200, 800), cor)
    desenho = ImageDraw.Draw(img)
    desenho.rectangle((40, 40, 1160, 760), outline='#c59b5a', width=8)
    try:
        fonte = ImageFont.truetype('arial.ttf', 64)
        fonte_pequena = ImageFont.truetype('arial.ttf', 32)
    except OSError:
        fonte = ImageFont.load_default(size=64)
        fonte_pequena = ImageFont.load_default(size=32)
    desenho.text((600, 360), texto, fill='#ffffff', font=fonte, anchor='mm')
    desenho.text((600, 460), 'BARBEARIA DO OESTE', fill='#c59b5a', font=fonte_pequena, anchor='mm')
    arquivo = io.BytesIO()
    img.save(arquivo, 'JPEG', quality=90)
    return ContentFile(arquivo.getvalue())


class Command(BaseCommand):
    help = 'Cria barbeiros, clientes, serviços, agendamentos e fotos de exemplo.'

    @transaction.atomic
    def handle(self, *args, **options):
        barbeiros = {}
        for username, nome, telefone, especialidade in BARBEIROS:
            usuario = self._usuario(username, 'BARBEIRO')
            barbeiros[username], _ = Barbeiro.objects.get_or_create(
                usuario=usuario,
                defaults={'nome': nome, 'telefone': telefone, 'especialidade': especialidade})

        clientes = {}
        for username, cpf, nome, telefone, email, faixa, sexo in CLIENTES:
            usuario = self._usuario(username, 'CLIENTE', email)
            clientes[username], _ = Cliente.objects.get_or_create(
                usuario=usuario,
                defaults={'cpf': cpf, 'nome': nome, 'telefone': telefone, 'email': email,
                          'faixa_etaria': faixa, 'sexo': sexo})

        servicos = {}
        for tipo, duracao, preco, ativo in SERVICOS:
            servicos[tipo], criado = Servico.objects.get_or_create(
                tipo=tipo, defaults={'duracao': duracao, 'preco': Decimal(preco), 'ativo': ativo})
            if criado:
                self.stdout.write(f'  Serviço criado: {servicos[tipo].get_tipo_display()}')

        self._agendamentos(barbeiros, clientes, servicos)
        self._fotos(barbeiros)

        self.stdout.write(self.style.SUCCESS(
            f'Pronto! Entre com barbeiro1, barbeiro2, cliente1 ou cliente2 — senha: {SENHA}'))

    def _usuario(self, username, tipo, email=''):
        usuario = Usuario.objects.filter(username=username).first()
        if usuario:
            return usuario
        usuario = Usuario.objects.create_user(username, email=email or f'{username}@barbearia.com',
                                              password=SENHA, tipo_usuario=tipo)
        self.stdout.write(f'  Usuário criado: {username} ({tipo})')
        return usuario

    def _agendamentos(self, barbeiros, clientes, servicos):
        b1, b2 = barbeiros['barbeiro1'], barbeiros['barbeiro2']
        c1, c2 = clientes['cliente1'], clientes['cliente2']
        if Agendamento.objects.filter(cliente__in=[c1, c2]).exists():
            self.stdout.write('  Agendamentos de exemplo já existem, nada a criar.')
            return

        hoje = timezone.localdate()
        exemplos = [
            # cliente, barbeiro, serviço, dias a partir de hoje, horário, observação, status
            (c1, b1, 'CABELO', 1, time(14, 0), 'Degradê baixo, por favor', 'AGENDADO'),
            (c2, b1, 'CABELO_SOBRANCELHA', 2, time(10, 0), 'Primeira vez na barbearia', 'AGENDADO'),
            (c1, b2, 'BARBA', 3, time(16, 30), 'Só acertar o contorno', 'AGENDADO'),
            (c2, b2, 'BARBA', 5, time(9, 0), 'Precisei desmarcar', 'CANCELADO'),
            (c1, b1, 'CABELO', -7, time(15, 0), 'Corte do mês passado', 'CONCLUIDO'),
            (c2, b2, 'BARBA', -3, time(11, 0), 'Atendimento já realizado', 'CONCLUIDO'),
        ]
        for cliente, barbeiro, tipo, dias, horario, observacao, status in exemplos:
            # objects.create não passa pelo clean(), por isso dá para gravar os exemplos do passado.
            Agendamento.objects.create(
                cliente=cliente, barbeiro=barbeiro, servico=servicos[tipo],
                data_agendamento=hoje + timedelta(days=dias), horario=horario,
                observacao=observacao, valor_total=servicos[tipo].preco, status=status)
        self.stdout.write(f'  {len(exemplos)} agendamentos criados (futuros, cancelado e concluídos).')

    def _fotos(self, barbeiros):
        criadas = 0
        for username, descricao, cor in FOTOS:
            barbeiro = barbeiros[username]
            if Galeria.objects.filter(barbeiro=barbeiro, descricao=descricao).exists():
                continue
            foto = Galeria(barbeiro=barbeiro, descricao=descricao)
            nome_arquivo = descricao.lower().replace(' ', '_') + '.jpg'
            foto.foto.save(nome_arquivo, gerar_imagem(descricao, cor), save=False)
            foto.save()  # o stdimage gera a miniatura aqui
            criadas += 1
        self.stdout.write(f'  {criadas} fotos criadas na galeria.')
