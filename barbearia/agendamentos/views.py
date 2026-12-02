from django.shortcuts import render, redirect
from .forms import ClienteForms, BarbeiroForms, ServicoForms, AgendamentoForms, UsuarioForms, GaleriaForms
from .models import Cliente, Agendamento, Galeria
from django.contrib import messages
from django.db.models import Q



# Create your views here.


"""     Cadastro   """
def CadastraCliente(request):
        if str(request.user) != 'AnonymousUser':
          if request.method == 'POST':
                    form = ClienteForms(request.POST, request.FILES)
                    if form.is_valid():
                             form.save()
                             messages.success(request, 'Cliente Cadastrado com sucesso' )
                             form = ClienteForms()
                    else:
                              messages.error(request, 'Erro ao salvar os dados') 
          else:
                    form = ClienteForms()
          context = {'form':form}
          return render (request, 'cadastrocliente.html', context )
        else: 
                return redirect('/admin/login/?next=/admin/')


def CadastraBarbeiro(request):
        if str(request.user) != 'AnonymousUser':
          if request.method == 'POST':
                    form = BarbeiroForms(request.POST, request.FILES)
                    if form.is_valid():
                             form.save()
                             messages.success(request, 'Barbeiro Cadastrado com sucesso' )
                             form = BarbeiroForms()
                    else:
                              messages.error(request, 'Erro ao salvar os dados') 
          else:
                    form = BarbeiroForms()
          context = {'form':form}
          return render (request, 'cadastrobarbeiro.html', context )
        else: 
                return redirect('/admin/login/?next=/admin/')

def CadastraServico(request):
        if str(request.user) != 'AnonymousUser':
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
        else: 
                return redirect('/admin/login/?next=/admin/')
                    

def CadastraAgendamento(request):
        if str(request.user) != 'AnonymousUser':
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
        else: 
                return redirect('/admin/login/?next=/admin/')          


def CadastraUsuario(request):
        if str(request.user) != 'AnonymousUser':
          if request.method == 'POST':
                    form = UsuarioForms(request.POST, request.FILES)
                    if form.is_valid():
                             form.save()
                             messages.success(request, 'Usuário Cadastrado com sucesso' )
                             form = UsuarioForms()
                    else:
                              messages.error(request, 'Erro ao salvar os dados') 
          else:
                    form = UsuarioForms()
          context = {'form':form}
          return render (request, 'cadastrousuario1.html', context )
        else: 
                return redirect('/admin/login/?next=/admin/') 
 
  
def CadastraGaleria(request):
        if str(request.user) != 'AnonymousUser':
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
        else: 
                return redirect('/admin/login/?next=/admin/')  

          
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