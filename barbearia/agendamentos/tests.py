"""Testes automáticos dos cenários obrigatórios do trabalho (seção 5 do enunciado) e da galeria.

Rodar com:  python manage.py test agendamentos
O Django cria um banco de teste temporário (test_barbearia) e o apaga no final.
As fotos enviadas nos testes vão para uma pasta temporária, não para a pasta media do projeto.
"""
import io
import os
import shutil
import tempfile
from datetime import timedelta

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone
from PIL import Image

from .models import Usuario, Cliente, Barbeiro, Servico, Agendamento, Galeria

MEDIA_TESTE = tempfile.mkdtemp()


def imagem_de_teste(nome='foto.jpg'):
    """Gera uma imagem JPEG em memória para simular o upload."""
    arquivo = io.BytesIO()
    Image.new('RGB', (800, 500), 'red').save(arquivo, 'JPEG')
    return SimpleUploadedFile(nome, arquivo.getvalue(), content_type='image/jpeg')


@override_settings(MEDIA_ROOT=MEDIA_TESTE)
class BaseBarbeariaTest(TestCase):
    """Massa de teste igual à do README: 2 barbeiros, 2 clientes, 1 serviço ativo e 1 inativo."""

    @classmethod
    def tearDownClass(cls):
        super().tearDownClass()
        shutil.rmtree(MEDIA_TESTE, ignore_errors=True)

    def setUp(self):
        criar = Usuario.objects.create_user
        self.u_barbeiro1 = criar('barbeiro1', password='Barbearia@2026', tipo_usuario='BARBEIRO')
        self.u_barbeiro2 = criar('barbeiro2', password='Barbearia@2026', tipo_usuario='BARBEIRO')
        self.u_cliente1 = criar('cliente1', password='Barbearia@2026', tipo_usuario='CLIENTE')
        self.u_cliente2 = criar('cliente2', password='Barbearia@2026', tipo_usuario='CLIENTE')

        self.barbeiro1 = Barbeiro.objects.create(usuario=self.u_barbeiro1, nome='Barbeiro Um',
                                                 telefone='48900000001', especialidade='CABELO')
        self.barbeiro2 = Barbeiro.objects.create(usuario=self.u_barbeiro2, nome='Barbeiro Dois',
                                                 telefone='48900000002', especialidade='BARBA')
        self.cliente1 = Cliente.objects.create(usuario=self.u_cliente1, cpf='11111111111', nome='Cliente Um',
                                               telefone='48911111111', email='cliente1@teste.com',
                                               faixa_etaria='ADULTO', sexo='MASCULINO')
        self.cliente2 = Cliente.objects.create(usuario=self.u_cliente2, cpf='22222222222', nome='Cliente Dois',
                                               telefone='48922222222', email='cliente2@teste.com',
                                               faixa_etaria='ADULTO', sexo='FEMININO')

        self.cabelo = Servico.objects.create(tipo='CABELO', duracao=45, preco=40)
        self.barba_inativa = Servico.objects.create(tipo='BARBA', duracao=30, preco=30, ativo=False)
        self.amanha = (timezone.localdate() + timedelta(days=1)).isoformat()

    def agendar(self, usuario, barbeiro, horario, servico=None, data=None):
        self.client.force_login(usuario)
        return self.client.post('/CadastraAgendamento/', {
            'barbeiro': barbeiro.pk,
            'servico': (servico or self.cabelo).pk,
            'data_agendamento': data or self.amanha,
            'horario': horario,
            'observacao': 'Teste automático',
        })


class CenariosObrigatoriosTest(BaseBarbeariaTest):
    """Os 13 cenários da seção 5 do enunciado, na mesma ordem da tabela do README."""

    def test_00_pagina_inicial_e_paginas_publicas(self):
        for url in ('/', '/servicos', '/listagaleria/'):
            self.assertEqual(self.client.get(url).status_code, 200)

    def test_01_username_ja_existente(self):
        resposta = self.client.post('/cadastro/', {
            'username': 'cliente1', 'email': 'outro@teste.com',
            'password1': 'Barbearia@2026', 'password2': 'Barbearia@2026', 'tipo_usuario': 'CLIENTE',
        })
        self.assertContains(resposta, 'já existe')
        self.assertEqual(Usuario.objects.filter(username='cliente1').count(), 1)

    def test_02_login_com_credenciais_incorretas(self):
        resposta = self.client.post('/login/', {'username': 'cliente1', 'password': 'senha-errada'})
        self.assertEqual(resposta.status_code, 200)  # continua na tela de login
        self.assertNotIn('_auth_user_id', self.client.session)

    def test_03_cliente_acessando_cadastro_de_servicos(self):
        self.client.force_login(self.u_cliente1)
        for url in ('/CadastraServico/', '/servicos/gerenciar/'):
            resposta = self.client.get(url, follow=True)
            self.assertRedirects(resposta, '/painel/')
            self.assertContains(resposta, 'Acesso negado')

    def test_04_barbeiro_acessando_agendamento_de_outro_barbeiro(self):
        self.agendar(self.u_cliente1, self.barbeiro1, '14:00')
        agendamento = Agendamento.objects.get()
        self.client.force_login(self.u_barbeiro2)
        self.assertEqual(self.client.get(f'/agendamentos/{agendamento.pk}/cancelar/').status_code, 404)
        self.assertEqual(self.client.post(f'/agendamentos/{agendamento.pk}/cancelar/').status_code, 404)
        agenda = self.client.get('/ConsultaAgendamentos/')
        self.assertNotIn(agendamento, agenda.context['agendamentos'])

    def test_05_mesmo_barbeiro_mesmo_horario(self):
        self.assertEqual(self.agendar(self.u_cliente1, self.barbeiro1, '14:00').status_code, 302)
        resposta = self.agendar(self.u_cliente2, self.barbeiro1, '14:00')
        self.assertContains(resposta, 'O barbeiro já tem um atendimento nesse horário')
        self.assertEqual(Agendamento.objects.count(), 1)

    def test_06_sobreposicao_pela_duracao_do_servico(self):
        self.agendar(self.u_cliente1, self.barbeiro1, '14:00')  # Cabelo: 14:00 às 14:45
        resposta = self.agendar(self.u_cliente2, self.barbeiro1, '14:30')
        self.assertContains(resposta, 'O barbeiro já tem um atendimento nesse horário')
        # Logo depois do fim do atendimento o horário está livre.
        self.assertEqual(self.agendar(self.u_cliente2, self.barbeiro1, '14:45').status_code, 302)

    def test_07_cliente_com_dois_barbeiros_no_mesmo_horario(self):
        self.agendar(self.u_cliente1, self.barbeiro1, '14:00')
        resposta = self.agendar(self.u_cliente1, self.barbeiro2, '14:00')
        self.assertContains(resposta, 'Você já tem um agendamento nesse horário')
        self.assertEqual(Agendamento.objects.count(), 1)

    def test_08_agendamento_em_data_passada(self):
        ontem = (timezone.localdate() - timedelta(days=1)).isoformat()
        resposta = self.agendar(self.u_cliente1, self.barbeiro1, '10:00', data=ontem)
        self.assertContains(resposta, 'Não é possível agendar em uma data ou horário que já passou')
        self.assertFalse(Agendamento.objects.exists())

    def test_09_cliente_ve_somente_os_proprios_agendamentos(self):
        self.agendar(self.u_cliente1, self.barbeiro1, '14:00')
        self.agendar(self.u_cliente2, self.barbeiro2, '15:00')
        self.client.force_login(self.u_cliente1)
        resposta = self.client.get('/meus-agendamentos/')
        mostrados = list(resposta.context['futuros']) + list(resposta.context['anteriores'])
        self.assertEqual([a.cliente for a in mostrados], [self.cliente1])

    def test_10_cliente_cancelando_agendamento_de_outro_cliente(self):
        self.agendar(self.u_cliente2, self.barbeiro1, '14:00')
        agendamento = Agendamento.objects.get()
        self.client.force_login(self.u_cliente1)
        self.assertEqual(self.client.post(f'/agendamentos/{agendamento.pk}/cancelar/').status_code, 404)
        agendamento.refresh_from_db()
        self.assertEqual(agendamento.status, 'AGENDADO')

    def test_11_barbeiro_cadastrando_fotografia(self):
        self.client.force_login(self.u_barbeiro1)
        # Mesmo enviando outro barbeiro à força no POST, vale o barbeiro logado.
        resposta = self.client.post('/CadastraGaleria/', {
            'descricao': 'Corte degradê', 'foto': imagem_de_teste(), 'barbeiro': self.barbeiro2.pk,
        })
        self.assertRedirects(resposta, '/galeria/minhas/')
        self.assertEqual(Galeria.objects.get().barbeiro, self.barbeiro1)

    def test_12_clique_na_foto_abre_modal(self):
        criada = Galeria.objects.create(barbeiro=self.barbeiro1, descricao='Corte degradê', foto=imagem_de_teste())
        foto = Galeria.objects.get(pk=criada.pk)  # relê do banco, como a view faz
        resposta = self.client.get('/listagaleria/')  # sem login
        self.assertContains(resposta, foto.foto.thumb.url)               # miniatura
        self.assertContains(resposta, f'data-bs-target="#foto{foto.pk}"')  # clique abre o modal
        self.assertContains(resposta, f'id="foto{foto.pk}"')               # modal na mesma página
        self.assertContains(resposta, foto.foto.url)                     # foto ampliada
        self.assertContains(resposta, 'Barbeiro Um')
        self.assertContains(resposta, 'data-bs-dismiss="modal"')         # botão de fechar

    def test_13_servico_inativo_indisponivel(self):
        self.client.force_login(self.u_cliente1)
        formulario = self.client.get('/CadastraAgendamento/').context['form']
        self.assertNotIn(self.barba_inativa, formulario.fields['servico'].queryset)
        resposta = self.agendar(self.u_cliente1, self.barbeiro1, '16:00', servico=self.barba_inativa)
        self.assertContains(resposta, 'Serviço indisponível para agendamento')
        self.assertNotContains(self.client.get('/servicos'), 'Barba')


class GaleriaTest(BaseBarbeariaTest):
    """Regras do RF08: cada barbeiro gerencia somente as próprias fotos."""

    def setUp(self):
        super().setUp()
        self.foto = Galeria.objects.create(barbeiro=self.barbeiro1, descricao='Corte degradê',
                                           foto=imagem_de_teste())
        self.foto = Galeria.objects.get(pk=self.foto.pk)  # relê do banco, como a view faz

    def test_miniatura_gerada(self):
        self.assertTrue(os.path.exists(self.foto.foto.thumb.path))
        self.assertLessEqual(max(Image.open(self.foto.foto.thumb.path).size), 250)

    def test_cliente_e_visitante_nao_cadastram_fotos(self):
        self.assertTrue(self.client.get('/CadastraGaleria/')['Location'].startswith('/login/'))
        self.client.force_login(self.u_cliente1)
        self.assertRedirects(self.client.get('/CadastraGaleria/'), '/painel/', fetch_redirect_response=False)

    def test_outro_barbeiro_nao_edita_nem_exclui(self):
        self.client.force_login(self.u_barbeiro2)
        self.assertEqual(self.client.post(f'/galeria/{self.foto.pk}/editar/', {'descricao': 'x'}).status_code, 404)
        self.assertEqual(self.client.post(f'/galeria/{self.foto.pk}/excluir/').status_code, 404)
        self.assertTrue(Galeria.objects.filter(pk=self.foto.pk, descricao='Corte degradê').exists())

    def test_dono_edita_e_exclui_com_confirmacao(self):
        self.client.force_login(self.u_barbeiro1)
        self.client.post(f'/galeria/{self.foto.pk}/editar/', {'descricao': 'Barba desenhada'})
        self.foto.refresh_from_db()
        self.assertEqual(self.foto.descricao, 'Barba desenhada')

        caminhos = [self.foto.foto.path, self.foto.foto.thumb.path]
        self.assertContains(self.client.get(f'/galeria/{self.foto.pk}/excluir/'), 'Sim, excluir')  # GET só confirma
        self.assertTrue(Galeria.objects.exists())
        self.client.post(f'/galeria/{self.foto.pk}/excluir/')
        self.assertFalse(Galeria.objects.exists())
        self.assertFalse(any(os.path.exists(c) for c in caminhos))  # arquivo e miniatura apagados
