
from django.contrib import admin
from django.conf import settings
from django.conf.urls.static import static
from django.urls import path, include
from agendamentos.views import index, servicos, cadastro, painel, perfil_cliente, perfil_barbeiro, CadastraServico, CadastraAgendamento, ConsultaClientes, ConsultaAgendamentos, CadastraGaleria, ListaGaleria
from django.contrib.auth import views as auth_views

urlpatterns = [
    path('admin/', admin.site.urls),
    path('login/', auth_views.LoginView.as_view(template_name='login.html'), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('', index, name='index'),
    path('servicos', servicos, name='servicos'),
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
    
]

if settings.DEBUG:
    urlpatterns +=static(
        settings.MEDIA_URL,
        document_root=settings.MEDIA_ROOT
    )
