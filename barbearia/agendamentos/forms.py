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

class ServicoAtivoChoiceField(forms.ModelChoiceField):
          def label_from_instance(self, servico):
                    return f'{servico.get_tipo_display()} - {servico.duracao} min - R$ {servico.preco}'


class AgendamentoForms (forms.ModelForm):
          # Cliente e valor total não aparecem: a view e o model preenchem automaticamente.
          servico = ServicoAtivoChoiceField(
                    label='Serviço',
                    queryset=Servico.objects.filter(ativo=True),  # serviço inativo nem aparece na lista
                    error_messages={'invalid_choice': 'Serviço indisponível para agendamento.'},
          )

          class Meta:
                    model = Agendamento
                    fields = ['barbeiro', 'servico', 'data_agendamento', 'horario', 'observacao']
                    widgets = {
                              'data_agendamento': forms.DateInput(attrs={'type': 'date'}, format='%Y-%m-%d'),
                              'horario': forms.TimeInput(attrs={'type': 'time'}, format='%H:%M'),
                    }


class GaleriaForms (forms.ModelForm):
          # O barbeiro não aparece: a view vincula ao barbeiro logado. A data é automática (auto_now_add).
          class Meta:
                    model = Galeria
                    fields = ['foto', 'descricao']
