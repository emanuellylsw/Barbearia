from django import forms 

from .models import *

class ClienteForms (forms.ModelForm):
          class Meta:
                    model = Cliente
                    fields = ['usuario', 'cpf', 'nome', 'telefone', 'email', 'faixa_etaria', 'sexo' ]

class BarbeiroForms (forms.ModelForm):
          class Meta:
                    model = Barbeiro
                    fields = ['usuario', 'nome', 'telefone', 'especialidade']

class ServicoForms (forms.ModelForm):
          class Meta:
                    model = Servico
                    fields = ['tipo', 'duracao', 'preco', 'ativo']

class AgendamentoForms (forms.ModelForm):
          class Meta:
                    model = Agendamento
                    fields = ['cliente', 'barbeiro', 'servico', 'idagendamento', 'data_agendamento', 'horario', 'observacao', 'valor_total']


class UsuarioForms (forms.ModelForm):
          class Meta:
                    model = Usuario
                    fields = ['username', 'password', 'tipo_usuario']
                    
class GaleriaForms (forms.ModelForm):
          class Meta:
                    model = Galeria
                    fields = '__all__'