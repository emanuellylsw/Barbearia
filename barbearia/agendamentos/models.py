from datetime import datetime, timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models
from django.utils import timezone
from django.contrib.auth.models import AbstractUser
from stdimage.models import StdImageField

class Usuario(AbstractUser):
        TIPO_USUARIO_CHOICES = [
                ('CLIENTE', 'cliente'),
                ('BARBEIRO', 'barbeiro'),
        ]
        
        tipo_usuario = models.CharField('Tipo de Usuário', max_length=8, choices=TIPO_USUARIO_CHOICES)

        def __str__(self):
                return self.username



class Cliente(models.Model):
          FAIXA_ETARIA_CHOICES = [
                    ('CRIANCA', 'Criança'),
                    ('ADOLESCENTE', 'Adolescente'),
                    ('ADULTO', 'Adulto'),
                    ('IDOSO', 'Idoso'),
          ]
          SEXO_CHOICES = [
                    ('MASCULINO', 'Masculino'),
                    ('FEMININO', 'Feminino'),         
          ]
          usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='Cliente')          
          cpf = models.CharField('CPF', max_length=11, primary_key=True)
          nome = models.CharField('Nome', max_length=60, null=False, blank=False)
          telefone = models.CharField('Telefone', max_length=13, null=False, unique=True, blank=False)
          email = models.EmailField('E-mail', null=False, unique=True, blank=False)
          faixa_etaria = models.CharField('Faixa Etária', max_length=15, choices=FAIXA_ETARIA_CHOICES, blank=False)
          sexo = models.CharField('Sexo', max_length=10, choices=SEXO_CHOICES, blank=False)
          
          def __str__(self):
                  return self.nome
          
class Barbeiro(models.Model):
          ESPECIALIDADE_CHOICES = [
                    ('CABELO', 'Cabelo'),
                    ('BARBA', 'Barba'),
                    ('DEPILACAO_NASAL', 'Depilação Nasal'),
                    ('CABELO_SOBRANCELHA', 'Cabelo + Sobrancelha'),
                    ]
          usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='barbeiro')          
          nome = models.CharField('Nome', max_length=60, null=False, blank=False)
          telefone = models.CharField('Telefone', max_length=13, null=False, unique=True, blank=False)
          especialidade = models.CharField('Especialidade', max_length=20, choices=ESPECIALIDADE_CHOICES)
          
          def __str__(self):
                  return self.nome

class Servico(models.Model):
          SERVICO_CHOICES = [
                    ('CABELO', 'Cabelo'),
                    ('BARBA', 'Barba'),
                    ('DEPILACAO_NASAL', 'Depilação Nasal'),
                    ('CABELO_SOBRANCELHA', 'Cabelo + Sobrancelha'),
                    ]
          tipo = models.CharField('Serviço', max_length=20, blank=False, null=False, choices=SERVICO_CHOICES)
          duracao = models.PositiveIntegerField('Tempo de duração', help_text='Duração em minutos',
                                                validators=[MinValueValidator(1, 'A duração deve ser maior que zero.')])
          preco = models.DecimalField('Preço do serviço', max_digits=5, decimal_places=2,
                                      validators=[MinValueValidator(Decimal('0.01'), 'O preço deve ser maior que zero.')])
          ativo = models.BooleanField('Serviço Disponível', default=True)
          
          def __str__(self):
                  return self.tipo
          
          
class Agendamento(models.Model):
          STATUS_CHOICES = [
                    ('AGENDADO', 'Agendado'),
                    ('CANCELADO', 'Cancelado'),
                    ('CONCLUIDO', 'Concluído'),
          ]
          cliente = models.ForeignKey(Cliente, on_delete=models.PROTECT, related_name='agendamentos')
          barbeiro = models.ForeignKey(Barbeiro, on_delete=models.PROTECT, related_name='agendamentos')
          servico = models.ForeignKey(Servico,on_delete=models.PROTECT, related_name='agendamentos') 
          idagendamento = models.BigAutoField('Identificador', primary_key=True, unique=True, blank=False, null=False)
          data_agendamento = models.DateField('Data do Agendamento')
          horario = models.TimeField('Horário Agendamento')
          observacao = models.TextField('Observação', max_length=200)
          valor_total = models.DecimalField('Valor Total', max_digits=5, decimal_places=2)
          status = models.CharField('Situação', max_length=10, choices=STATUS_CHOICES, default='AGENDADO')
         
          
          def __str__(self):
                    return self.observacao

          # ---------- Regras de negócio do agendamento (RF05) ----------

          def inicio(self):
                    """Data e hora de início do atendimento, no fuso horário do projeto."""
                    return timezone.make_aware(datetime.combine(self.data_agendamento, self.horario))

          def fim(self):
                    """Horário de término = início + duração do serviço."""
                    return self.inicio() + timedelta(minutes=self.servico.duracao)

          def _tem_conflito(self, agendamentos):
                    """True se algum agendamento ativo da lista se sobrepõe ao intervalo deste.
                    Dois intervalos se sobrepõem quando um começa antes do outro terminar."""
                    inicio, fim = self.inicio(), self.fim()
                    outros = (agendamentos.filter(status='AGENDADO', data_agendamento=self.data_agendamento)
                              .exclude(pk=self.pk)
                              .select_related('servico'))
                    return any(inicio < outro.fim() and outro.inicio() < fim for outro in outros)

          def clean(self):
                    # Se faltar algum campo obrigatório, o próprio formulário já mostra o erro.
                    if not (self.cliente_id and self.barbeiro_id and self.servico_id
                            and self.data_agendamento and self.horario):
                              return
                    # As regras valem para agendamentos ativos; cancelados ou concluídos não bloqueiam horário.
                    if self.status != 'AGENDADO':
                              return

                    if self._state.adding:
                              # Regra 8: só serviço ativo.
                              if not self.servico.ativo:
                                        raise ValidationError({'servico': 'Serviço indisponível para agendamento.'})
                              # Regra 3: nada antes do momento atual.
                              if self.inicio() <= timezone.now():
                                        raise ValidationError('Não é possível agendar em uma data ou horário que já passou.')
                              # Regra 6: valor calculado pelo preço do serviço.
                              self.valor_total = self.servico.preco

                    # Regra 4 + atenção da duração: o barbeiro não pode ter atendimentos sobrepostos.
                    if self._tem_conflito(Agendamento.objects.filter(barbeiro_id=self.barbeiro_id)):
                              raise ValidationError({'horario': 'O barbeiro já tem um atendimento nesse horário. Escolha outro horário ou outro barbeiro.'})
                    # Regra 5: o cliente também não pode ter dois atendimentos ao mesmo tempo.
                    if self._tem_conflito(Agendamento.objects.filter(cliente_id=self.cliente_id)):
                              raise ValidationError({'horario': 'Você já tem um agendamento nesse horário.'})

          def pode_cancelar(self):
                    """Só agendamentos ativos e que ainda não aconteceram podem ser cancelados (RF07, regra 4)."""
                    return self.status == 'AGENDADO' and self.inicio() > timezone.now()

          def pode_concluir(self):
                    """Só agendamentos ativos cujo horário já chegou podem ser marcados como concluídos."""
                    return self.status == 'AGENDADO' and self.inicio() <= timezone.now()

          def save(self, *args, **kwargs):
                    if self.valor_total is None and self.servico_id:
                              self.valor_total = self.servico.preco
                    super().save(*args, **kwargs)

class Galeria(models.Model):
        barbeiro = models.ForeignKey(Barbeiro, on_delete=models.PROTECT, related_name='fotos_servicos')
        foto = StdImageField('Foto do Serviço', upload_to='fotos_servicos', variations={'thumb':(250,250)})
        descricao = models.CharField('Descrição do Serviço', max_length=200, blank=False, null=False)
        data = models.DateField('Data da publicação', blank=False, auto_now_add=True)
        
        def __str__(self):
                return self.descricao
          
