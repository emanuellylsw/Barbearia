from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from agendamentos.models import *

@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
          list_display = ('username', 'password', 'tipo_usuario')

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
          list_display = ('cpf', 'nome', 'telefone', 'email', 'faixa_etaria', 'sexo')

@admin.register(Barbeiro)
class BarbeiroAdmin(admin.ModelAdmin):
          list_display = ('nome', 'telefone', 'especialidade')
          
@admin.register(Servico)
class ServicoAdmin(admin.ModelAdmin):
          list_display = ('tipo', 'duracao', 'preco', 'ativo')


@admin.register(Galeria)
class GaleriaAdmin(admin.ModelAdmin):
          list_display = ('barbeiro', 'foto', 'data', 'descricao')


@admin.register(Agendamento)
class AgendamentoAdmin(admin.ModelAdmin):
          list_display = ('idagendamento', 'cliente', 'barbeiro', 'servico', 'data_agendamento', 'horario', 'valor_total', 'status')
          list_filter = ('status', 'barbeiro', 'data_agendamento')
          readonly_fields = ('valor_total',)  # calculado pelo preço do serviço
