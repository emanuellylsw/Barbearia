from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.db.models import Q
from django.shortcuts import render, redirect

from .decorators import perfil_requerido
from .forms import ClienteForms, BarbeiroForms, ServicoForms, AgendamentoForms, CadastroUsuarioForm, GaleriaForms
from .models import Cliente, Barbeiro, Agendamento, Galeria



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
        if request.method == 'POST':
                  form = AgendamentoForms(request.POST, request.FILES)
                  if form.is_valid():
                           form.save()
                           messages.success(request, 'Agendamento Cadastrado com sucesso' )
                           form = AgendamentoForms()
                  else:
                            messages.error(request, 'Erro ao salvar os dados') 
        else:
                  form = AgendamentoForms()
        context = {'form':form}
        return render (request, 'cadastroagendamento.html', context )


@perfil_requerido('BARBEIRO')
def CadastraGaleria(request):
        if request.method == 'POST':
                  form = GaleriaForms(request.POST, request.FILES)
                  if form.is_valid():
                           form.save()
                           messages.success(request, 'Galeria Cadastrada com sucesso' )
                           form = GaleriaForms()
                  else:
                            messages.error(request, 'Erro ao salvar os dados') 
        else:
                  form = GaleriaForms()
        context = {'form':form}
        return render (request, 'cadastragaleria.html', context ) 

          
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

@perfil_requerido('BARBEIRO')
def ConsultaAgendamentos (request):
        context = {
                'agendamentos': Agendamento.objects.filter(valor_total__lte=25)
        }
        return render (request, 'consultagendamentos.html', context)

"""def ConsultaClientes (request):
        context = {
                'clientes': Cliente.objects.filter( Q(faixa_etaria='ADULTO') | Q(sexo='MASCULINO'))
        }
        return render (request, 'consultaclientes.html', context)"""

@perfil_requerido('BARBEIRO')
def ConsultaClientes (request):
        context = {
                'clientes': Cliente.objects.values('nome', 'email')
        }
        return render (request, 'consultaclientes.html', context)

def ListaGaleria (request):
        context = {
                'galerias': Galeria.objects.all()
        }
        return render (request, 'consultagaleria.html', context)









def index(request):
          return render (request, 'index.html')

def servicos(request):
          return render (request, 'servicos.html')
