# Barbearia — Sistema de agendamentos em Django

Trabalho final da unidade curricular **Programação Back-End I** do Curso Superior de Análise e Desenvolvimento de Sistemas (ADS) do **IFSC**. Professor: Michel Kramer de Macedo.

## Integrantes

| Nome | Matrícula |
|------|-----------|
| _preencher_ | _preencher_ |
| _preencher_ | _preencher_ |

## Descrição do sistema

Sistema web para uma barbearia gerenciar clientes, barbeiros, serviços, agendamentos e uma galeria de fotos dos serviços realizados. Existem dois perfis de usuário, **CLIENTE** e **BARBEIRO**, e cada um tem acesso somente às próprias funcionalidades. As permissões são verificadas no back-end, então também valem quando alguém digita a URL diretamente.

| Requisito | O que o sistema faz |
|-----------|---------------------|
| RF01 | Cadastro com username único, confirmação de senha e senha armazenada como hash. Login, logout (via POST) e painel por perfil. |
| RF02 / RF03 | Cadastro de cliente e de barbeiro vinculado automaticamente ao usuário logado. Cada um edita somente os próprios dados. |
| RF04 | O barbeiro cadastra, edita, ativa e desativa serviços. Os serviços ativos são públicos (`/servicos`). |
| RF05 | O cliente agenda um serviço. O sistema bloqueia data/hora no passado, serviço inativo e conflitos de horário (considerando a duração) do barbeiro e do próprio cliente. O valor é calculado automaticamente. |
| RF06 | O cliente vê os próprios agendamentos, separados em futuros e anteriores. O barbeiro vê a própria agenda ordenada por data e hora e os clientes que atendeu. |
| RF07 | Cancelamento, conclusão e exclusão com página de confirmação, requisição POST e proteção CSRF. Um agendamento já realizado não pode ser cancelado, e só agendamentos cancelados podem ser excluídos. |
| RF08 / RF09 | O barbeiro publica fotos vinculadas a ele automaticamente e edita ou exclui só as próprias. A galeria pública mostra miniaturas, e a foto ampliada abre num modal do Bootstrap. |
| RF10 | Controle de acesso com `@login_required` e com o decorador `@perfil_requerido` (`agendamentos/decorators.py`). |

## Tecnologias utilizadas

- Python 3.13
- Django 5.2 LTS
- MySQL 8.0 com o driver `mysqlclient`
- Bootstrap 5 (via `django-bootstrap5`)
- `django-stdimage` e Pillow para upload de imagens e geração das miniaturas

> **Por que Django 5.2 e não 6.x?** O Django 6.1 exige MySQL 8.4 ou mais recente. O servidor usado no curso é MySQL 8.0, por isso o projeto usa o Django 5.2, que é a versão LTS (suporte estendido) compatível com MySQL 8.0.

### Dependências (`requirements.txt`)

| Pacote | Versão | Para que serve |
|--------|--------|----------------|
| Django | 5.2.20 | Framework web |
| asgiref, sqlparse, tzdata | 3.13.0, 0.6.1, 2026.6 | Dependências do Django (`tzdata` fornece os fusos horários no Windows) |
| mysqlclient | 2.3.2 | Conexão com o MySQL |
| django-bootstrap5 | 26.4 | Tags `{% bootstrap_form %}`, `{% bootstrap_messages %}` etc. |
| django-stdimage | 6.0.2 | Campo `StdImageField`, que gera a miniatura `thumb` (250×250) |
| pillow | 13.0.0 | Processamento das imagens |

## Estrutura do projeto

```
Barbearia/
├── README.md
├── requirements.txt
├── .gitignore
└── barbearia/                 ← pasta do manage.py
    ├── manage.py
    ├── barbearia/             ← configurações (settings.py, urls.py)
    ├── media/                 ← fotos enviadas (criada automaticamente, fora do Git)
    └── agendamentos/          ← app único
        ├── models.py          ← Usuario, Cliente, Barbeiro, Servico, Agendamento, Galeria
        ├── forms.py
        ├── views.py
        ├── decorators.py      ← @perfil_requerido
        ├── admin.py
        ├── migrations/
        ├── static/css/
        └── templates/
```

## Instalação e execução (Windows / PowerShell)

### 1. Pré-requisitos

- Python 3.13 (ou 3.10+)
- MySQL Server 8.0 ou mais recente, com o MySQL Workbench (opcional, para visualizar o banco)
- Git

### 2. Clonar o projeto e criar o ambiente virtual

```powershell
git clone <url-do-repositorio> Barbearia
cd Barbearia
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

> Se o PowerShell bloquear o `Activate.ps1`, execute uma vez: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

### 3. Configurar o banco de dados

No MySQL Workbench (ou no cliente `mysql`), crie o banco:

```sql
CREATE DATABASE barbearia CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
```

O `settings.py` **não contém senha**. Os dados de conexão vêm de variáveis de ambiente:

| Variável | Padrão se não for definida |
|----------|----------------------------|
| `DB_NAME` | `barbearia` |
| `DB_USER` | `barbearia` |
| `DB_PASSWORD` | _(vazio)_ |
| `DB_HOST` | `localhost` |
| `DB_PORT` | `3306` |

Defina as variáveis no PowerShell antes de rodar os comandos. Elas valem só para aquela janela do terminal:

```powershell
$env:DB_USER="root"
$env:DB_PASSWORD="sua_senha_do_mysql"
```

### 4. Criar as tabelas e iniciar o servidor

```powershell
cd barbearia
python manage.py migrate
python manage.py createsuperuser   # opcional: acesso ao /admin/
python manage.py runserver
```

Acesse <http://127.0.0.1:8000/>.

As fotos da galeria são salvas em `barbearia/media/fotos_servicos/`. Com `DEBUG = True`, o próprio Django serve esses arquivos (configurado no `urls.py`).

## Criando usuários e testando os perfis

Os usuários são criados pela própria tela de cadastro. Sugestão de massa de teste:

| Usuário | Tipo | Depois do cadastro, completar o perfil com |
|---------|------|--------------------------------------------|
| `barbeiro1` | BARBEIRO | Nome, telefone (somente números, com DDD) e especialidade |
| `barbeiro2` | BARBEIRO | Outro nome e **outro telefone** (o telefone é único) |
| `cliente1` | CLIENTE | CPF (11 dígitos), nome, telefone, e-mail, faixa etária e sexo |
| `cliente2` | CLIENTE | **Outro** CPF, telefone e e-mail (os três são únicos) |

Passo a passo:

1. Acesse **Criar conta** (`/cadastro/`), informe username, e-mail, senha, confirmação e tipo. Use uma senha que passe nas regras do Django, por exemplo `Barbearia@2026`.
2. Depois de criar a conta, o sistema faz o login e abre o formulário do perfil (cliente ou barbeiro). Preencha e salve.
3. Clique em **Sair** no painel e repita para os outros usuários.
4. Entre como `barbeiro1`, abra **Gerenciar serviços** e cadastre pelo menos dois serviços. Por exemplo: Cabelo, 45 min, R$ 40,00; e Barba, 30 min, R$ 30,00. Desative um terceiro serviço para o teste de serviço inativo.
5. Ainda como barbeiro, publique duas fotos em **Cadastrar foto na galeria**.

### Principais URLs

| URL | Quem acessa |
|-----|-------------|
| `/` , `/servicos` , `/listagaleria/` | Todos, inclusive visitantes |
| `/cadastro/` , `/login/` | Visitantes |
| `/painel/` | Usuários logados |
| `/perfil/cliente/` , `/CadastraAgendamento/` , `/meus-agendamentos/` | Cliente |
| `/perfil/barbeiro/` , `/servicos/gerenciar/` , `/CadastraServico/` , `/ConsultaAgendamentos/` , `/ConsultaClientes/` , `/CadastraGaleria/` , `/galeria/minhas/` | Barbeiro |
| `/agendamentos/<id>/cancelar/` | Cliente ou barbeiro dono do agendamento |
| `/agendamentos/<id>/concluir/` , `/agendamentos/<id>/excluir/` | Barbeiro dono do agendamento |
| `/galeria/<id>/editar/` , `/galeria/<id>/excluir/` | Barbeiro dono da foto |
| `/admin/` | Superusuário |

## Cenários de teste e evidências

Os cenários abaixo são os cenários obrigatórios do enunciado. Para cada um há um roteiro reproduzível, o resultado esperado, o resultado obtido e a evidência (print salvo em `docs/evidencias/`).

> **Antes de começar:** tenha a massa de teste da seção anterior criada. Para obter o `<id>` de um agendamento, passe o mouse sobre o botão **Cancelar** na lista ou veja o campo *Identificador* no `/admin/`.

| # | Cenário | Roteiro | Resultado esperado | Resultado obtido | Evidência |
|---|---------|---------|--------------------|------------------|-----------|
| 1 | Cadastro de username já existente | Em `/cadastro/`, tente criar outra conta com o username `cliente1`. | Cadastro rejeitado, com a mensagem de que o usuário já existe. | _preencher_ | `01-username-duplicado.png` |
| 2 | Login com credenciais incorretas | Em `/login/`, informe `cliente1` com uma senha errada. | Acesso negado, com a mensagem de usuário ou senha incorretos. | _preencher_ | `02-login-incorreto.png` |
| 3 | Cliente tentando acessar cadastro de serviços | Logado como `cliente1`, digite na barra de endereço `/CadastraServico/` (e também `/servicos/gerenciar/`). | Volta ao painel com a mensagem "Acesso negado: seu perfil não tem permissão…". | _preencher_ | `03-cliente-cadastro-servico.png` |
| 4 | Barbeiro tentando acessar agendamento de outro barbeiro | Crie um agendamento de `cliente1` com `barbeiro1` e anote o `<id>`. Logado como `barbeiro2`, acesse `/agendamentos/<id>/cancelar/`. A agenda (`/ConsultaAgendamentos/`) de `barbeiro2` também não mostra esse agendamento. | Página 404 (o agendamento não é encontrado para esse barbeiro). | _preencher_ | `04-barbeiro-outro-agendamento.png` |
| 5 | Dois agendamentos para o mesmo barbeiro no mesmo horário | Como `cliente1`, agende com `barbeiro1` amanhã às 14:00. Como `cliente2`, tente agendar com `barbeiro1` amanhã às 14:00. | Segundo agendamento rejeitado: "O barbeiro já tem um atendimento nesse horário…". | _preencher_ | `05-mesmo-barbeiro-mesmo-horario.png` |
| 6 | Agendamentos sobrepostos pela duração do serviço | Com o agendamento do cenário 5 (Cabelo, 45 min, das 14:00 às 14:45), como `cliente2` tente agendar com `barbeiro1` amanhã às 14:30. | Agendamento conflitante rejeitado com a mesma mensagem. Às 14:45 o agendamento é aceito. | _preencher_ | `06-sobreposicao-duracao.png` |
| 7 | Cliente tentando agendar dois barbeiros no mesmo horário | Como `cliente1` (que já tem 14:00 amanhã com `barbeiro1`), tente agendar com `barbeiro2` amanhã às 14:00. | Segundo agendamento rejeitado: "Você já tem um agendamento nesse horário." | _preencher_ | `07-cliente-dois-barbeiros.png` |
| 8 | Agendamento em data passada | Como `cliente1`, tente agendar para ontem (ou para hoje num horário que já passou). | Agendamento rejeitado: "Não é possível agendar em uma data ou horário que já passou." | _preencher_ | `08-data-passada.png` |
| 9 | Cliente consultando agendamentos | Crie agendamentos para `cliente1` e para `cliente2`. Logado como `cliente1`, abra **Meus agendamentos**. | Aparecem somente os agendamentos de `cliente1`, separados em futuros e anteriores. | _preencher_ | `09-meus-agendamentos.png` |
| 10 | Cliente tentando cancelar agendamento de outro cliente | Anote o `<id>` de um agendamento de `cliente2`. Logado como `cliente1`, acesse `/agendamentos/<id>/cancelar/`. | Operação negada (página 404). O agendamento continua AGENDADO. | _preencher_ | `10-cancelar-de-outro-cliente.png` |
| 11 | Barbeiro cadastrando fotografia | Logado como `barbeiro1`, abra **Cadastrar foto na galeria**, envie uma imagem com descrição. O formulário não tem campo de barbeiro. | A foto aparece em **Minhas fotos** de `barbeiro1` e, na galeria, com o nome dele. `barbeiro2` não consegue editar nem excluir a foto (404 em `/galeria/<id>/editar/`). | _preencher_ | `11-foto-barbeiro.png` |
| 12 | Clique em fotografia da galeria | Acesse `/listagaleria/` (pode ser sem login) e clique numa miniatura. | Abre um modal na mesma página com a foto ampliada, a descrição, o barbeiro e o botão Fechar. | _preencher_ | `12-modal-galeria.png` |
| 13 | Seleção de serviço inativo | Como `barbeiro1`, desative um serviço em **Gerenciar serviços**. Como `cliente1`, abra **Agendar horário**. | O serviço inativo não aparece na lista. Se o ID dele for enviado à força, o sistema responde "Serviço indisponível para agendamento." Ele também some de `/servicos`. | _preencher_ | `13-servico-inativo.png` |

### Outras regras que podem ser demonstradas

- **Cancelamento com confirmação:** **Cancelar** abre uma página de confirmação, e o cancelamento só acontece ao confirmar (POST com CSRF). Depois aparece a mensagem de resultado.
- **Agendamento já realizado:** um agendamento cujo horário já passou não mostra o botão de cancelar. Se a URL for acessada diretamente, o sistema recusa com mensagem.
- **Exclusão pelo barbeiro:** só agendamentos com status CANCELADO podem ser excluídos.
- **Senha criptografada:** no `/admin/` (ou na tabela `agendamentos_usuario` no Workbench), o campo `password` aparece como `pbkdf2_sha256$...`, nunca em texto puro.
- **Dados duplicados:** CPF, telefone e e-mail repetidos no cadastro de cliente, e telefone repetido no de barbeiro, são rejeitados com mensagem.

## Observações de segurança

- Nenhuma senha de banco fica no código: tudo vem de variáveis de ambiente.
- O `.gitignore` exclui `venv/`, `__pycache__/`, `media/` e `.env`.
- A `SECRET_KEY` do `settings.py` é a chave de desenvolvimento gerada pelo Django (`django-insecure-...`). Em produção ela deveria vir de uma variável de ambiente, com `DEBUG = False`.
