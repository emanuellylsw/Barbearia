from functools import wraps

from django.contrib import messages
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect


def perfil_requerido(*perfis):
    """Libera a view somente para usuários autenticados com um dos perfis informados.

    Uso: @perfil_requerido('BARBEIRO')
    - Visitante (sem login): vai para a tela de login e volta para a página pedida.
    - Perfil errado: recebe a mensagem de acesso negado e vai para o painel.
    A checagem é feita no back-end, então vale mesmo se a pessoa digitar a URL.
    """
    def decorador(view):
        @wraps(view)
        def wrapper(request, *args, **kwargs):
            if not request.user.is_authenticated:
                return redirect_to_login(request.get_full_path())
            if request.user.tipo_usuario not in perfis:
                messages.error(request, 'Acesso negado: seu perfil não tem permissão para acessar essa página.')
                return redirect('painel')
            return view(request, *args, **kwargs)
        return wrapper
    return decorador
