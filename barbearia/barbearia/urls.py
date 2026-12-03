
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include
from agendamentos.views import index, servicos, cadastro, painel, perfil_cliente, perfil_barbeiro, gerenciar_servicos, editar_servico, alternar_servico, meus_agendamentos, cancelar_agendamento, concluir_agendamento, excluir_agendamento, CadastraServico, CadastraAgendamento, ConsultaClientes, ConsultaAgendamentos, CadastraGaleria, ListaGaleria, minhas_fotos, editar_foto, excluir_foto
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('', index, name='index'),
    path('servicos', servicos, name='servicos'),
    path('servicos/gerenciar/', gerenciar_servicos, name='gerenciar_servicos'),
    path('servicos/<int:pk>/editar/', editar_servico, name='editar_servico'),
    path('servicos/<int:pk>/alternar/', alternar_servico, name='alternar_servico'),
    path('meus-agendamentos/', meus_agendamentos, name='meus_agendamentos'),
    path('agendamentos/<int:pk>/cancelar/', cancelar_agendamento, name='cancelar_agendamento'),
    path('agendamentos/<int:pk>/concluir/', concluir_agendamento, name='concluir_agendamento'),
    path('agendamentos/<int:pk>/excluir/', excluir_agendamento, name='excluir_agendamento'),
    path('cadastro/', cadastro, name='cadastro'),
    path('painel/', painel, name='painel'),
    path('perfil/cliente/', perfil_cliente, name='perfil_cliente'),
    path('perfil/barbeiro/', perfil_barbeiro, name='perfil_barbeiro'),
    path('CadastraServico/', CadastraServico, name='CadastraServico'),
    path('CadastraAgendamento/', CadastraAgendamento, name='CadastraAgendamento'),
    path('CadastraGaleria/', CadastraGaleria, name='CadastraGaleria'),
    path('ConsultaClientes/', ConsultaClientes, name='ConsultaClientes'),
    path('ConsultaAgendamentos/', ConsultaAgendamentos, name='ConsultaAgendamentos'),
    path('listagaleria/', ListaGaleria, name='ListaGaleria'),
    path('galeria/minhas/', minhas_fotos, name='minhas_fotos'),
    path('galeria/<int:pk>/editar/', editar_foto, name='editar_foto'),
    path('galeria/<int:pk>/excluir/', excluir_foto, name='excluir_foto'),
    
]

if settings.DEBUG:
    urlpatterns +=static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
