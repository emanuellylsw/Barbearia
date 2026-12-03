from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import get_object_or_404, render, redirect
from django.utils import timezone
from django.views.decorators.http import require_POST

from .decorators import perfil_requerido
from .forms import ClienteForms, BarbeiroForms, ServicoForms, AgendamentoForms, CadastroUsuarioForm, GaleriaForms
from .models import Cliente, Barbeiro, Servico, Agendamento, Galeria



# Create your views here.


"""     Conta e perfis   """
def cadastro(request):
        """Cria a conta (Usuario), faz o login e leva ao formulário do perfil certo."""
        if request.user.is_authenticated:
                return redirect('painel')
        if request.method == 'POST':
                form = CadastroUsuarioForm(request.POST)
                if form.is_valid():
                        usuario = form.save()  # a senha é salva criptografada
                        login(request, usuario)
                        messages.success(request, 'Conta criada! Agora complete o seu cadastro.')
                        if usuario.tipo_usuario == 'CLIENTE':
                                return redirect('perfil_cliente')
                        return redirect('perfil_barbeiro')
                messages.error(request, 'Não foi possível criar a conta. Verifique os dados.')
        else:
                form = CadastroUsuarioForm()
        context = {'form': form, 'titulo': 'Criar conta', 'botao': 'Criar conta'}
        return render(request, 'formulario.html', context)


@login_required
def painel(request):
        """Página inicial depois do login: mostra os atalhos do perfil do usuário."""
        usuario = request.user
        perfil = None
        if usuario.tipo_usuario == 'CLIENTE':
                perfil = Cliente.objects.filter(usuario=usuario).first()
        elif usuario.tipo_usuario == 'BARBEIRO':
                perfil = Barbeiro.objects.filter(usuario=usuario).first()
        return render(request, 'painel.html', {'perfil': perfil})


@perfil_requerido('CLIENTE')
def perfil_cliente(request):
        """Cria ou edita o cadastro de cliente do usuário logado (nunca o de outra pessoa)."""
        cliente = Cliente.objects.filter(usuario=request.user).first()
        if request.method == 'POST':
                form = ClienteForms(request.POST, instance=cliente)
                if form.is_valid():
                        novo = form.save(commit=False)
                        novo.usuario = request.user  # vínculo automático com o usuário logado
                        novo.save()
                        messages.success(request, 'Cadastro de cliente salvo com sucesso')
                        return redirect('painel')
                messages.error(request, 'Erro ao salvar os dados')
        else:
                inicial = {} if cliente else {'email': request.user.email}
                form = ClienteForms(instance=cliente, initial=inicial)
        context = {'form': form, 'titulo': 'Meu cadastro de cliente', 'botao': 'Salvar'}
        return render(request, 'formulario.html', context)


@perfil_requerido('BARBEIRO')
def perfil_barbeiro(request):
        """Cria ou edita o cadastro de barbeiro do usuário logado (nunca o de outra pessoa)."""
        barbeiro = Barbeiro.objects.filter(usuario=request.user).first()
        if request.method == 'POST':
                form = BarbeiroForms(request.POST, instance=barbeiro)
                if form.is_valid():
                        novo = form.save(commit=False)
                        novo.usuario = request.user  # vínculo automático com o usuário logado
                        novo.save()
                        messages.success(request, 'Cadastro de barbeiro salvo com sucesso')
                        return redirect('painel')
                messages.error(request, 'Erro ao salvar os dados')
        else:
                form = BarbeiroForms(instance=barbeiro)
        context = {'form': form, 'titulo': 'Meu cadastro de barbeiro', 'botao': 'Salvar'}
        return render(request, 'formulario.html', context)


"""     Cadastro   """
@perfil_requerido('BARBEIRO')
def CadastraServico(request):
        if request.method == 'POST':
                  form = ServicoForms(request.POST, request.FILES)
                  if form.is_valid():
                           form.save()
                           messages.success(request, 'Serviço Cadastrado com sucesso' )
                           form = ServicoForms()
                  else:
                            messages.error(request, 'Erro ao salvar os dados') 
        else:
                  form = ServicoForms()
        context = {'form':form}
        return render (request, 'cadastroservico.html', context )


@perfil_requerido('CLIENTE')
def CadastraAgendamento(request):
        # Regra 2: o cliente vem do usuário logado, nunca do formulário.
        cliente = Cliente.objects.filter(usuario=request.user).first()
        if cliente is None:
                messages.warning(request, 'Complete o seu cadastro de cliente antes de agendar.')
                return redirect('perfil_cliente')

        agendamento = Agendamento(cliente=cliente)
        if request.method == 'POST':
                form = AgendamentoForms(request.POST, instance=agendamento)
                if form.is_valid():  # aqui o model.clean() aplica as regras de conflito e data
                        form.save()
                        messages.success(request, 'Agendamento realizado com sucesso')
                        return redirect('painel')
                messages.error(request, 'Não foi possível realizar o agendamento. Veja o motivo abaixo.')
        else:
                form = AgendamentoForms(instance=agendamento)
        context = {'form': form}
        return render(request, 'cadastroagendamento.html', context)


"""     Gerenciamento de serviços (somente barbeiro)   """
@perfil_requerido('BARBEIRO')
def gerenciar_servicos(request):
        context = {'servicos': Servico.objects.order_by('-ativo', 'tipo')}
        return render(request, 'gerenciar_servicos.html', context)


@perfil_requerido('BARBEIRO')
def editar_servico(request, pk):
        servico = get_object_or_404(Servico, pk=pk)
        if request.method == 'POST':
                form = ServicoForms(request.POST, instance=servico)
                if form.is_valid():
                        form.save()
                        messages.success(request, 'Serviço alterado com sucesso')
                        return redirect('gerenciar_servicos')
                messages.error(request, 'Erro ao salvar os dados')
        else:
                form = ServicoForms(instance=servico)
        context = {'form': form, 'titulo': 'Editar serviço', 'botao': 'Salvar'}
        return render(request, 'formulario.html', context)


@perfil_requerido('BARBEIRO')
@require_POST  # altera dados, então só aceita POST (com CSRF)
def alternar_servico(request, pk):
        servico = get_object_or_404(Servico, pk=pk)
        servico.ativo = not servico.ativo
        servico.save(update_fields=['ativo'])
        situacao = 'ativado' if servico.ativo else 'desativado'
        messages.success(request, f'Serviço {servico.get_tipo_display()} {situacao}.')
        return redirect('gerenciar_servicos')


"""     Galeria (RF08 e RF09)   """
@perfil_requerido('BARBEIRO')
def CadastraGaleria(request):
        # Regra 2 do RF08: o barbeiro vem do usuário logado, nunca do formulário.
        barbeiro = Barbeiro.objects.filter(usuario=request.user).first()
        if barbeiro is None:
                messages.warning(request, 'Complete o seu cadastro de barbeiro antes de publicar fotos.')
                return redirect('perfil_barbeiro')

        if request.method == 'POST':
                form = GaleriaForms(request.POST, request.FILES)
                if form.is_valid():
                        foto = form.save(commit=False)
                        foto.barbeiro = barbeiro  # vínculo automático com o barbeiro logado
                        foto.save()
                        messages.success(request, 'Foto publicada na galeria com sucesso.')
                        return redirect('minhas_fotos')
                messages.error(request, 'Erro ao salvar a foto. Verifique os dados.')
        else:
                form = GaleriaForms()
        context = {'form': form, 'titulo': 'Cadastrar foto na galeria', 'botao': 'Publicar'}
        return render(request, 'formulario.html', context)


def _foto_do_barbeiro(request, pk):
        """Busca a foto só entre as do barbeiro logado: a de outro barbeiro dá 404 (regra 3 do RF08)."""
        return get_object_or_404(Galeria.objects.select_related('barbeiro'), pk=pk, barbeiro__usuario=request.user)


@perfil_requerido('BARBEIRO')
def minhas_fotos(request):
        context = {'fotos': Galeria.objects.filter(barbeiro__usuario=request.user).order_by('-data', '-id')}
        return render(request, 'minhas_fotos.html', context)


@perfil_requerido('BARBEIRO')
def editar_foto(request, pk):
        foto = _foto_do_barbeiro(request, pk)
        if request.method == 'POST':
                form = GaleriaForms(request.POST, request.FILES, instance=foto)
                if form.is_valid():
                        form.save()
                        messages.success(request, 'Foto alterada com sucesso.')
                        return redirect('minhas_fotos')
                messages.error(request, 'Erro ao salvar a foto. Verifique os dados.')
        else:
                form = GaleriaForms(instance=foto)
        context = {'form': form, 'titulo': 'Editar foto', 'botao': 'Salvar'}
        return render(request, 'formulario.html', context)


@perfil_requerido('BARBEIRO')
def excluir_foto(request, pk):
        foto = _foto_do_barbeiro(request, pk)
        if request.method == 'POST':
                foto.foto.delete(save=False)  # apaga o arquivo e a miniatura da pasta media
                foto.delete()
                messages.success(request, 'Foto excluída com sucesso.')
                return redirect('minhas_fotos')
        return render(request, 'confirmar_foto.html', {'foto': foto})


def ListaGaleria(request):
        # Pública (visitante, cliente e barbeiro): a galeria mostra as fotos de todos os barbeiros.
        context = {'galerias': Galeria.objects.select_related('barbeiro').order_by('-data', '-id')}
        return render(request, 'consultagaleria.html', context)

          
"""     Consultas  """

"""def ConsultaClientes (request):
        context = {
                'clientes': Cliente.objects.all()
        }
        return render (request, 'consultaclientes.html', context)

def ConsultaAgendamentos (request):
        context = {
                'agendamentos': Agendamento.objects.all()
        }
        return render (request, 'consultagendamentos.html', context)"""

def _futuros():
        """Filtro do ORM para agendamentos de agora em diante (data maior que hoje, ou hoje a partir da hora atual)."""
        agora = timezone.localtime()
        return Q(data_agendamento__gt=agora.date()) | Q(data_agendamento=agora.date(), horario__gte=agora.time())


@perfil_requerido('CLIENTE')
def meus_agendamentos(request):
        # Regra 1: o cliente só vê os próprios agendamentos.
        agendamentos = (Agendamento.objects
                        .filter(cliente__usuario=request.user)
                        .select_related('barbeiro', 'servico'))
        context = {
                'futuros': agendamentos.filter(_futuros()).order_by('data_agendamento', 'horario'),
                'anteriores': agendamentos.exclude(_futuros()).order_by('-data_agendamento', '-horario'),
        }
        return render(request, 'meus_agendamentos.html', context)


@perfil_requerido('BARBEIRO')
def ConsultaAgendamentos (request):
        # Regra 2: o barbeiro só vê os agendamentos vinculados a ele, ordenados por data e horário.
        context = {
                'agendamentos': (Agendamento.objects
                                 .filter(barbeiro__usuario=request.user)
                                 .select_related('cliente', 'servico')
                                 .order_by('data_agendamento', 'horario'))
        }
        return render (request, 'consultagendamentos.html', context)

"""def ConsultaClientes (request):
        context = {
                'clientes': Cliente.objects.filter( Q(faixa_etaria='ADULTO') | Q(sexo='MASCULINO'))
        }
        return render (request, 'consultaclientes.html', context)"""

@perfil_requerido('BARBEIRO')
def ConsultaClientes (request):
        # Só os clientes que têm agendamento com o barbeiro logado (nada de objects.all()).
        context = {
                'clientes': (Cliente.objects
                             .filter(agendamentos__barbeiro__usuario=request.user)
                             .distinct()
                             .order_by('nome')
                             .values('nome', 'email'))
        }
        return render (request, 'consultaclientes.html', context)


"""     Cancelamento, conclusão e exclusão (RF07)   """
def _agendamento_do_usuario(request, pk):
        """Busca o agendamento só entre os do usuário logado: o de outra pessoa dá 404."""
        agendamentos = Agendamento.objects.select_related('cliente', 'barbeiro', 'servico')
        if request.user.tipo_usuario == 'CLIENTE':
                agendamentos = agendamentos.filter(cliente__usuario=request.user)
        else:
                agendamentos = agendamentos.filter(barbeiro__usuario=request.user)
        return get_object_or_404(agendamentos, pk=pk)


def _lista_do_usuario(request):
        return 'meus_agendamentos' if request.user.tipo_usuario == 'CLIENTE' else 'ConsultaAgendamentos'


def _confirmar(request, agendamento, acao, botao):
        """Página de confirmação (GET). A operação em si só acontece no POST, com CSRF."""
        context = {
                'titulo': f'{acao} agendamento',
                'agendamento': agendamento,
                'botao': botao,
                'voltar': _lista_do_usuario(request),
        }
        return render(request, 'confirmar.html', context)


@perfil_requerido('CLIENTE', 'BARBEIRO')
def cancelar_agendamento(request, pk):
        agendamento = _agendamento_do_usuario(request, pk)
        if not agendamento.pode_cancelar():
                messages.error(request, 'Este agendamento não pode ser cancelado: ele já foi realizado ou já não está ativo.')
                return redirect(_lista_do_usuario(request))
        if request.method == 'POST':
                agendamento.status = 'CANCELADO'  # não apaga: preserva o histórico
                agendamento.save(update_fields=['status'])
                messages.success(request, 'Agendamento cancelado com sucesso.')
                return redirect(_lista_do_usuario(request))
        return _confirmar(request, agendamento, 'Cancelar', 'Sim, cancelar')


@perfil_requerido('BARBEIRO')
def concluir_agendamento(request, pk):
        agendamento = _agendamento_do_usuario(request, pk)
        if not agendamento.pode_concluir():
                messages.error(request, 'Só é possível concluir um agendamento ativo cujo horário já chegou.')
                return redirect('ConsultaAgendamentos')
        if request.method == 'POST':
                agendamento.status = 'CONCLUIDO'
                agendamento.save(update_fields=['status'])
                messages.success(request, 'Atendimento marcado como concluído.')
                return redirect('ConsultaAgendamentos')
        return _confirmar(request, agendamento, 'Concluir', 'Sim, concluir')


@perfil_requerido('BARBEIRO')
def excluir_agendamento(request, pk):
        agendamento = _agendamento_do_usuario(request, pk)
        if agendamento.status != 'CANCELADO':
                messages.error(request, 'Só é possível excluir agendamentos cancelados. Cancele antes de excluir.')
                return redirect('ConsultaAgendamentos')
        if request.method == 'POST':
                agendamento.delete()
                messages.success(request, 'Agendamento excluído com sucesso.')
                return redirect('ConsultaAgendamentos')
        return _confirmar(request, agendamento, 'Excluir', 'Sim, excluir')









def index(request):
          return render (request, 'index.html')

def servicos(request):
          # Pública: mostra só os serviços ativos (RF04, regra 5).
          context = {'servicos': Servico.objects.filter(ativo=True).order_by('tipo')}
          return render (request, 'servicos.html', context)
