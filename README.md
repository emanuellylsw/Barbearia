# Barbearia do Oeste — Sistema de Agendamento

Sistema web em Django para uma barbearia. Clientes criam a conta, consultam os serviços e agendam horários com os barbeiros. Barbeiros acompanham a própria agenda, gerenciam os serviços oferecidos e publicam fotos dos trabalhos na galeria.

Trabalho final da unidade curricular **Programação Back-End I**, IFSC.

---

## Sumário

1. [Funcionalidades](#funcionalidades)
2. [Arquitetura (MTV)](#arquitetura-mtv)
3. [Tecnologias](#tecnologias)
4. [Instalação](#instalação)
5. [Banco de dados (MySQL) e arquivo .env](#banco-de-dados-mysql-e-arquivo-env)
6. [Usuários de teste](#usuários-de-teste)
7. [Testes](#testes)
8. [Segurança](#segurança)
9. [Equipe](#equipe)

---

## Funcionalidades

| Perfil | O que pode fazer |
|---|---|
| **Visitante** | Ver a página inicial, a lista de serviços ativos (preço e duração) e a galeria de trabalhos; criar conta. |
| **Cliente** | Completar o próprio cadastro; agendar horário (barbeiro, serviço, data e hora); ver seus agendamentos separados em *Próximos* e *Anteriores*; cancelar agendamentos que ainda não aconteceram. |
| **Barbeiro** | Completar o próprio cadastro; ver a própria agenda ordenada por data e hora; concluir, cancelar e excluir (só os já cancelados) os seus agendamentos; consultar os clientes que atendeu; cadastrar, editar, ativar e desativar serviços; publicar, editar e excluir as próprias fotos na galeria. |

### Regras de negócio

- **Senha protegida:** o cadastro usa o `UserCreationForm` do Django, que confere a confirmação de senha, aplica as regras de senha e grava a senha como hash (`pbkdf2_sha256`), nunca em texto puro. O username é único.
- **Perfil vinculado ao usuário logado:** os cadastros de cliente e de barbeiro são ligados automaticamente ao usuário da sessão. Ninguém consegue editar o cadastro de outra pessoa.
- **Dados únicos:** CPF (chave primária), telefone e e-mail do cliente, e telefone do barbeiro, não se repetem. CPF tem 11 dígitos e telefone só aceita números, com DDD.
- **Serviços:** preço e duração precisam ser **maiores que zero**. Desativar um serviço não apaga o registro, só o tira da lista pública e do agendamento.
- **Agendamento:**
    - não pode ser feito em **data ou horário que já passou**;
    - só aceita **serviços ativos**;
    - **não há conflito de horário:** o intervalo `[início, início + duração do serviço)` não pode se sobrepor a outro agendamento `AGENDADO` do **mesmo barbeiro** nem do **mesmo cliente**. Exemplo: um Cabelo de 45 min às 14:00 bloqueia 14:30, mas libera 14:45;
    - cliente, valor total (preço do serviço) e status (`AGENDADO`) são definidos pelo sistema, nunca pelo formulário.
- **Status:** `AGENDADO`, `CANCELADO` e `CONCLUIDO`. Cancelar muda o status e **não apaga** o agendamento, então o histórico fica preservado.
- **Cancelar, concluir e excluir:** passam por uma página de confirmação e só acontecem via **POST com CSRF**. Só o cliente ou o barbeiro do agendamento pode cancelar, e só enquanto o horário não chegou. Concluir é do barbeiro, depois que o horário chegou. Excluir é do barbeiro, e só para agendamentos já cancelados.
- **Galeria:** a foto é vinculada automaticamente ao barbeiro logado, e cada barbeiro edita e exclui só as próprias fotos. A miniatura é gerada sozinha no upload, e a foto ampliada abre num modal do Bootstrap, sem trocar de página.

---

## Arquitetura (MTV)

O Django segue o padrão **MTV (Model–Template–View)**:

```
Navegador ──► urls.py ──► View ──► Model ◄──► Banco (MySQL)
                           │
                           └──► Template (HTML + Bootstrap) ──► Navegador
```

| Camada | Onde fica | Responsabilidade |
|---|---|---|
| **Model** | `agendamentos/models.py` | Entidades e regras ligadas aos dados: `Usuario` (usuário customizado com `tipo_usuario` CLIENTE/BARBEIRO), `Cliente`, `Barbeiro`, `Servico`, `Agendamento` (com `status` e a validação de horário no `clean()`) e `Galeria` (foto com miniatura gerada pelo *stdimage*). |
| **View** | `agendamentos/views.py` | Recebe a requisição, aplica o controle de acesso (`@login_required` e `@perfil_requerido`), consulta os models filtrando pelo usuário logado e escolhe o template. |
| **Decorador** | `agendamentos/decorators.py` | `@perfil_requerido('CLIENTE')` / `@perfil_requerido('BARBEIRO')`: barra no servidor quem não está logado ou não tem o perfil certo. |
| **Forms** | `agendamentos/forms.py` | Validação de entrada: cadastro com senha, CPF, telefone, preço e duração, e o agendamento só com serviços ativos. |
| **Template** | `agendamentos/templates/` | HTML com Django Template Language e Bootstrap 5. Todas as páginas herdam de `base.html` (cabeçalho, menu, rodapé e tema). `formulario.html` é um formulário genérico reaproveitado. |
| **URLs** | `barbearia/urls.py` | Liga cada endereço à sua view e, em desenvolvimento, serve os arquivos de `media/`. |
| **Configuração** | `barbearia/settings.py` | Apps instalados, usuário customizado, fuso `America/Sao_Paulo`, conexão MySQL e leitura do `.env` (segredos fora do código). |

### Modelos e relacionamentos

| Model | Campos principais | Relacionamento |
|---|---|---|
| `Usuario` | herda de `AbstractUser` + `tipo_usuario` | — |
| `Cliente` | CPF (chave primária), nome, telefone, e-mail, faixa etária, sexo | OneToOne com `Usuario` |
| `Barbeiro` | nome, telefone, especialidade | OneToOne com `Usuario` |
| `Servico` | tipo, duração (min), preço, ativo | — |
| `Agendamento` | data, horário, observação, valor total, status | FK para `Cliente`, `Barbeiro` e `Servico` |
| `Galeria` | foto (`StdImageField`, miniatura 250×250), descrição, data | FK para `Barbeiro` |

### Estrutura de pastas

```
Barbearia/
├── README.md
├── requirements.txt
├── .gitignore
└── barbearia/                  # pasta do manage.py
    ├── manage.py
    ├── .env.example            # modelo de configuração (o .env fica fora do Git)
    ├── barbearia/              # projeto (settings, urls, wsgi)
    ├── media/fotos_servicos/   # fotos enviadas (criada sozinha, fora do Git)
    └── agendamentos/           # app principal
        ├── models.py
        ├── views.py
        ├── forms.py
        ├── decorators.py       # @perfil_requerido
        ├── admin.py
        ├── tests.py            # 18 testes automatizados
        ├── management/commands/popular_demo.py   # dados de exemplo
        ├── migrations/
        ├── static/css/style.css
        └── templates/          # base.html + páginas
```

### Principais rotas

| Rota | Acesso | Descrição |
|---|---|---|
| `/` | público | Página inicial |
| `/servicos` | público | Serviços ativos com preço e duração |
| `/listagaleria/` | público | Galeria com miniaturas e modal de foto ampliada |
| `/cadastro/` | público | Criar conta (cliente ou barbeiro) |
| `/login/` · `/logout/` | público / logado | Login e logout (logout só por POST) |
| `/painel/` | logado | Painel com os atalhos do perfil |
| `/perfil/cliente/` | cliente | Cadastro e edição dos próprios dados |
| `/CadastraAgendamento/` | cliente | Novo agendamento |
| `/meus-agendamentos/` | cliente | Próximos e anteriores, com cancelamento |
| `/perfil/barbeiro/` | barbeiro | Cadastro e edição dos próprios dados |
| `/ConsultaAgendamentos/` | barbeiro | Agenda do barbeiro, ordenada por data e hora |
| `/ConsultaClientes/` | barbeiro | Clientes que têm ou tiveram agendamento com ele |
| `/servicos/gerenciar/` · `/CadastraServico/` · `/servicos/<id>/editar/` · `/servicos/<id>/alternar/` | barbeiro | Serviços: listar, cadastrar, editar, ativar/desativar |
| `/CadastraGaleria/` · `/galeria/minhas/` · `/galeria/<id>/editar/` · `/galeria/<id>/excluir/` | barbeiro | Publicar e gerenciar as próprias fotos |
| `/agendamentos/<id>/cancelar/` | cliente ou barbeiro do agendamento | Cancelamento (confirmação + POST + CSRF) |
| `/agendamentos/<id>/concluir/` · `/agendamentos/<id>/excluir/` | barbeiro do agendamento | Concluir / excluir cancelado (confirmação + POST + CSRF) |
| `/admin/` | superusuário | Admin do Django |

Quem tenta abrir uma rota sem permissão é barrado no servidor: vai para o login, se não estiver logado, ou volta ao painel com a mensagem "Acesso negado", se o perfil não tiver acesso. Um agendamento ou uma foto de outra pessoa responde **404**, porque a busca já é filtrada pelo dono.

---

## Tecnologias

| Tecnologia | Versão | Uso |
|---|---|---|
| Python | 3.13 | Linguagem |
| Django | 5.2.20 (LTS) | Framework web (MTV, ORM, autenticação, migrações, testes) |
| django-bootstrap5 | 26.4 | Formulários, mensagens e CSS/JS do Bootstrap 5 nos templates |
| django-stdimage | 6.0.2 | Campo de imagem com miniatura automática (`thumb` 250×250) |
| Pillow | 13.0.0 | Processamento de imagens (usado pelo stdimage) |
| mysqlclient | 2.3.2 | Driver do MySQL |
| asgiref, sqlparse, tzdata | 3.13.0, 0.6.1, 2026.6 | Dependências do Django (`tzdata` fornece os fusos horários no Windows) |
| MySQL | 8.0 | Banco de dados (testado com o servidor 8.0.46) |
| Bootstrap | 5 | Layout responsivo, cards, tabelas e modais, com tema escuro e dourado |

> **Por que Django 5.2 e não 6.x?** O Django 6.1 exige MySQL 8.4 ou mais recente. O servidor usado no curso é MySQL 8.0, por isso o projeto usa o Django 5.2, que é a versão LTS (suporte estendido) compatível com MySQL 8.0.

---

## Instalação

> Pré-requisitos: **Python 3.10 ou superior** (usamos o 3.13), **Git** e um servidor **MySQL 8.0** em execução. No Windows, o MySQL Server e o Workbench são instalados juntos pelo **MySQL Installer** ([dev.mysql.com/downloads/installer](https://dev.mysql.com/downloads/installer/)). Ao instalar o Python, marque **"Add python.exe to PATH"**.

### 1. Obter o código

```powershell
git clone <url-do-repositorio> Barbearia
cd Barbearia
```

### 2. Criar e ativar o ambiente virtual

**Windows (PowerShell)**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

> Se o PowerShell bloquear o `Activate.ps1`, rode uma vez: `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar as dependências

```powershell
pip install --upgrade pip
pip install -r requirements.txt
```

> **Erro ao instalar `mysqlclient`?** No Windows ele normalmente instala direto pelo *wheel* do `pip`. No Linux, instale antes `sudo apt install python3-dev default-libmysqlclient-dev build-essential pkg-config`. No macOS, `brew install mysql-client pkg-config`.

### 4. Configurar o banco e o `.env`

Crie o banco no MySQL e o arquivo `.env` a partir do `.env.example`, como mostra a [próxima seção](#banco-de-dados-mysql-e-arquivo-env).

### 5. Criar as tabelas e iniciar o servidor

```powershell
cd barbearia
python manage.py migrate
python manage.py runserver
```

Acesse **http://127.0.0.1:8000/**.

---

## Banco de dados (MySQL) e arquivo .env

Credenciais e chave secreta **não ficam no código**. O `barbearia/settings.py` lê o arquivo `.env` da pasta do `manage.py`, se ele existir, e as variáveis definidas no terminal têm prioridade sobre ele. O `.env` está no `.gitignore` e nunca vai para o repositório: só o modelo `.env.example`, vazio.

### 1. Criar o banco

No MySQL Workbench (ou no cliente `mysql`):

```sql
CREATE DATABASE barbearia CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
```

### 2. Criar o `.env` a partir do modelo

Na pasta `barbearia/` (a do `manage.py`):

**Windows (PowerShell)**
```powershell
Copy-Item .env.example .env
notepad .env
```

**macOS / Linux**
```bash
cp .env.example .env
```

Depois, preencha o `.env` com os seus dados:

```dotenv
DB_NAME=barbearia
DB_USER=root
DB_PASSWORD=sua-senha-do-mysql
DB_HOST=localhost
DB_PORT=3306
DJANGO_SECRET_KEY=
```

| Variável | Para que serve | Se ficar em branco |
|---|---|---|
| `DB_NAME` | Nome do banco | `barbearia` |
| `DB_USER` | Usuário do MySQL | `barbearia` |
| `DB_PASSWORD` | Senha do MySQL | vazia (o MySQL vai recusar) |
| `DB_HOST` | Servidor | `localhost` |
| `DB_PORT` | Porta | `3306` |
| `DJANGO_SECRET_KEY` | Chave criptográfica do Django (sessões, CSRF) | usa a chave de desenvolvimento `django-insecure-...` (**só para desenvolvimento**) |

Para gerar uma `DJANGO_SECRET_KEY` nova:

```powershell
python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
```

**Alternativa sem `.env`:** defina as variáveis no PowerShell antes de rodar os comandos. Elas valem só para aquela janela:

```powershell
$env:DB_USER="root"
$env:DB_PASSWORD="sua-senha-do-mysql"
```

### 3. Criar as tabelas

```powershell
python manage.py migrate
```

> **Problemas comuns**
> - `Access denied for user`: a senha ou o usuário do MySQL estão errados ou não foram informados. Confira `DB_USER` e `DB_PASSWORD` no `.env`.
> - `Unknown database 'barbearia'`: faltou o passo 1.
> - Para rodar os testes, o usuário do MySQL precisa de permissão para criar e apagar o banco temporário `test_barbearia`. O `root` já tem.

---

## Usuários de teste

### Opção A: dados de exemplo prontos (recomendado)

Um comando cria tudo o que é preciso para ver todas as telas funcionando:

```powershell
python manage.py popular_demo
```

| Item | O que é criado |
|---|---|
| Usuários | `barbeiro1` (Carlos Silva), `barbeiro2` (João Souza), `cliente1` (Pedro Lima), `cliente2` (Ana Costa). **Senha de todos: `Barbearia@2026`** |
| Serviços | Cabelo (45 min, R$ 40), Barba (30 min, R$ 30), Cabelo + Sobrancelha (60 min, R$ 55) e Depilação Nasal **inativo** |
| Agendamentos | 3 futuros, 1 cancelado e 2 concluídos, entre os dois barbeiros e os dois clientes |
| Galeria | 4 fotos, 2 de cada barbeiro, com miniatura |

O comando pode ser rodado mais de uma vez: o que já existe não é duplicado.

### Opção B: pela interface

1. Abra **http://127.0.0.1:8000/cadastro/** e crie a conta com username, e-mail, senha, confirmação e **tipo** (cliente ou barbeiro). Use uma senha que passe nas regras do Django, por exemplo `Barbearia@2026`.
2. O sistema faz o login e abre o formulário do perfil. Preencha e salve:
    - **barbeiro:** nome, telefone (só números, com DDD) e especialidade;
    - **cliente:** CPF (11 dígitos), nome, telefone, e-mail, faixa etária e sexo.
3. Repita para ter pelo menos **2 barbeiros e 2 clientes**, com telefones, CPFs e e-mails diferentes, porque esses campos são únicos.
4. Entre como barbeiro, abra **Gerenciar serviços** e cadastre os serviços. Desative um deles para o teste de serviço inativo.
5. Ainda como barbeiro, publique fotos em **Cadastrar foto na galeria**.

### Administrador

Para acessar o `/admin/` do Django:

```powershell
python manage.py createsuperuser
```

---

## Testes

O sistema foi testado de duas formas: **manualmente**, pelo navegador, seguindo os 13 cenários obrigatórios do enunciado, e com **testes automáticos** do Django que repetem esses mesmos cenários.

### Testes manuais (cenários do enunciado)

Executados pela equipe no navegador, com os usuários de teste da seção anterior. Para cada cenário há o roteiro, o resultado esperado, o resultado obtido e a evidência (print salvo em `docs/evidencias/`).

> Para obter o `<id>` de um agendamento, passe o mouse sobre o botão **Cancelar** na lista ou veja o campo *Identificador* no `/admin/`.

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
| 9 | Cliente consultando agendamentos | Crie agendamentos para `cliente1` e para `cliente2`. Logado como `cliente1`, abra **Meus agendamentos**. | Aparecem somente os agendamentos de `cliente1`, separados em próximos e anteriores. | _preencher_ | `09-meus-agendamentos.png` |
| 10 | Cliente tentando cancelar agendamento de outro cliente | Anote o `<id>` de um agendamento de `cliente2`. Logado como `cliente1`, acesse `/agendamentos/<id>/cancelar/`. | Operação negada (página 404). O agendamento continua AGENDADO. | _preencher_ | `10-cancelar-de-outro-cliente.png` |
| 11 | Barbeiro cadastrando fotografia | Logado como `barbeiro1`, abra **Cadastrar foto na galeria**, envie uma imagem com descrição. O formulário não tem campo de barbeiro. | A foto aparece em **Minhas fotos** de `barbeiro1` e, na galeria, com o nome dele. `barbeiro2` não consegue editar nem excluir a foto (404 em `/galeria/<id>/editar/`). | _preencher_ | `11-foto-barbeiro.png` |
| 12 | Clique em fotografia da galeria | Acesse `/listagaleria/` (pode ser sem login) e clique numa miniatura. | Abre um modal na mesma página com a foto ampliada, a descrição, o barbeiro e o botão Fechar. | _preencher_ | `12-modal-galeria.png` |
| 13 | Seleção de serviço inativo | Como `barbeiro1`, desative um serviço em **Gerenciar serviços**. Como `cliente1`, abra **Agendar horário**. | O serviço inativo não aparece na lista. Se o ID dele for enviado à força, o sistema responde "Serviço indisponível para agendamento." Ele também some de `/servicos`. | _preencher_ | `13-servico-inativo.png` |

#### Outras regras que podem ser demonstradas

- **Cancelamento com confirmação:** **Cancelar** abre uma página de confirmação, e o cancelamento só acontece ao confirmar (POST com CSRF). Depois aparece a mensagem de resultado.
- **Agendamento já realizado:** um agendamento cujo horário já passou não mostra o botão de cancelar. Se a URL for acessada diretamente, o sistema recusa com mensagem.
- **Exclusão pelo barbeiro:** só agendamentos com status CANCELADO podem ser excluídos.
- **Senha criptografada:** no `/admin/` (ou na tabela `agendamentos_usuario` no Workbench), o campo `password` aparece como `pbkdf2_sha256$...`, nunca em texto puro.
- **Dados duplicados:** CPF, telefone e e-mail repetidos no cadastro de cliente, e telefone repetido no de barbeiro, são rejeitados com mensagem.

### Testes automáticos (gerados com auxílio de IA)

Os testes automáticos ficam em `barbearia/agendamentos/tests.py` e usam o `TestCase` do Django. Eles foram **escritos com o auxílio de uma ferramenta de IA (Claude, da Anthropic)** e executados pela equipe no MySQL. Eles repetem os cenários manuais de forma automática, então dá para conferir tudo de novo depois de qualquer alteração no código.

O Django cria um banco temporário `test_barbearia`, roda os testes e apaga esse banco no final, sem alterar os dados do banco `barbearia`. As fotos enviadas durante os testes vão para uma pasta temporária, não para a `media/`.

#### Como executar

```powershell
cd barbearia
python manage.py test agendamentos -v 2
```

#### Resultado obtido

```text
$ python manage.py test agendamentos -v 2
Found 18 test(s).
Creating test database for alias 'default' ('test_barbearia')...
...
test_00_pagina_inicial_e_paginas_publicas ... ok
test_01_username_ja_existente ... ok
...
test_13_servico_inativo_indisponivel ... ok
...
----------------------------------------------------------------------
Ran 18 tests in 14.218s

OK
Destroying test database for alias 'default' ('test_barbearia')...
```

Evidência: `00-testes-automaticos.png`.

#### Mapeamento cenário → teste

| # | Cenário obrigatório | Classe | Teste (`test_…`) |
|---|---|---|---|
| — | Páginas públicas abrem sem login | `CenariosObrigatoriosTest` | `00_pagina_inicial_e_paginas_publicas` |
| 1 | Cadastro de username já existente | `CenariosObrigatoriosTest` | `01_username_ja_existente` |
| 2 | Login com credenciais incorretas | `CenariosObrigatoriosTest` | `02_login_com_credenciais_incorretas` |
| 3 | Cliente tentando acessar cadastro de serviços | `CenariosObrigatoriosTest` | `03_cliente_acessando_cadastro_de_servicos` |
| 4 | Barbeiro tentando acessar agendamento de outro barbeiro | `CenariosObrigatoriosTest` | `04_barbeiro_acessando_agendamento_de_outro_barbeiro` |
| 5 | Mesmo barbeiro no mesmo horário | `CenariosObrigatoriosTest` | `05_mesmo_barbeiro_mesmo_horario` |
| 6 | Sobreposição pela duração do serviço | `CenariosObrigatoriosTest` | `06_sobreposicao_pela_duracao_do_servico` |
| 7 | Cliente com dois barbeiros no mesmo horário | `CenariosObrigatoriosTest` | `07_cliente_com_dois_barbeiros_no_mesmo_horario` |
| 8 | Agendamento em data passada | `CenariosObrigatoriosTest` | `08_agendamento_em_data_passada` |
| 9 | Cliente consultando agendamentos | `CenariosObrigatoriosTest` | `09_cliente_ve_somente_os_proprios_agendamentos` |
| 10 | Cliente cancelando agendamento de outro cliente | `CenariosObrigatoriosTest` | `10_cliente_cancelando_agendamento_de_outro_cliente` |
| 11 | Barbeiro cadastrando fotografia | `CenariosObrigatoriosTest` | `11_barbeiro_cadastrando_fotografia` |
| 12 | Clique na foto abre o modal | `CenariosObrigatoriosTest` | `12_clique_na_foto_abre_modal` |
| 13 | Serviço inativo indisponível | `CenariosObrigatoriosTest` | `13_servico_inativo_indisponivel` |
| + | *Complementar:* miniatura gerada no upload | `GaleriaTest` | `miniatura_gerada` |
| + | *Complementar:* cliente e visitante não publicam fotos | `GaleriaTest` | `cliente_e_visitante_nao_cadastram_fotos` |
| + | *Complementar:* barbeiro não edita nem exclui foto de outro | `GaleriaTest` | `outro_barbeiro_nao_edita_nem_exclui` |
| + | *Complementar:* dono edita e exclui com confirmação (apaga arquivo e miniatura) | `GaleriaTest` | `dono_edita_e_exclui_com_confirmacao` |
| | | | **Total: 18** |

---

## Segurança

- Nenhuma senha de banco fica no código: tudo vem do `.env` ou de variáveis de ambiente.
- O `.gitignore` exclui `venv/`, `__pycache__/`, `media/` e `.env`.
- Senhas dos usuários são gravadas como hash pelo Django.
- Todo formulário POST tem `{% csrf_token %}`, e o logout só aceita POST.
- O controle de acesso é feito no back-end (`@perfil_requerido` e buscas filtradas pelo usuário logado), não só escondendo botões.
- A `SECRET_KEY` padrão é a de desenvolvimento gerada pelo Django (`django-insecure-...`). Em produção, ela deve vir de `DJANGO_SECRET_KEY`, com `DEBUG = False`.

---

## Equipe

**Instituto Federal de Santa Catarina (IFSC)**

**Curso:** Análise e Desenvolvimento de Sistemas · **Unidade curricular:** Programação Back-End I · **Professor:** Michel Kramer de Macedo

| Integrante |
|---|
| Erick |
| Emanuelly |
