from django import forms
from django.contrib.auth.forms import UserCreationForm

from .models import *


def _somente_digitos(valor, mensagem):
    if not valor.isdigit():
        raise forms.ValidationError(mensagem)
    return valor


class CadastroUsuarioForm(UserCreationForm):
    """Criação de conta. O UserCreationForm já valida username repetido, confirmação
    de senha, regras de senha do Django e salva a senha criptografada (hash)."""
    email = forms.EmailField(label='E-mail', required=True)

    class Meta(UserCreationForm.Meta):
        model = Usuario
        fields = ['username', 'email', 'tipo_usuario']


class ClienteForms (forms.ModelForm):
          # O campo "usuario" não aparece: a view vincula ao usuário logado.
          class Meta:
                    model = Cliente
                    fields = ['cpf', 'nome', 'telefone', 'email', 'faixa_etaria', 'sexo' ]

          def __init__(self, *args, **kwargs):
                    super().__init__(*args, **kwargs)
                    if not self.instance._state.adding:
                              # O CPF é a chave primária do cliente, então não pode ser alterado na edição.
                              self.fields['cpf'].disabled = True

          def clean_cpf(self):
                    cpf = self.cleaned_data['cpf']
                    _somente_digitos(cpf, 'Informe apenas números no CPF, sem pontos ou traço.')
                    if len(cpf) != 11:
                              raise forms.ValidationError('O CPF deve ter 11 dígitos.')
                    return cpf

          def clean_telefone(self):
                    telefone = _somente_digitos(self.cleaned_data['telefone'], 'Informe apenas números no telefone, com DDD.')
                    if len(telefone) < 10:
                              raise forms.ValidationError('Informe o telefone com DDD.')
                    return telefone

class BarbeiroForms (forms.ModelForm):
          class Meta:
                    model = Barbeiro
                    fields = ['nome', 'telefone', 'especialidade']

          def clean_telefone(self):
                    telefone = _somente_digitos(self.cleaned_data['telefone'], 'Informe apenas números no telefone, com DDD.')
                    if len(telefone) < 10:
                              raise forms.ValidationError('Informe o telefone com DDD.')
                    return telefone

class ServicoForms (forms.ModelForm):
          class Meta:
                    model = Servico
                    fields = ['tipo', 'duracao', 'preco', 'ativo']

class AgendamentoForms (forms.ModelForm):
          class Meta:
                    model = Agendamento
                    fields = ['cliente', 'barbeiro', 'servico', 'idagendamento', 'data_agendamento', 'horario', 'observacao', 'valor_total']


class GaleriaForms (forms.ModelForm):
          class Meta:
                    model = Galeria
                    fields = '__all__'
