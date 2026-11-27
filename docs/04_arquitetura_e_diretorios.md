# 04 — Arquitetura e Estrutura de Diretórios — MVP 01

> **Padrão Adotado:** **Monólito Modular com Arquitetura Limpa e Processos Independentes**.
> O núcleo de domínio (`core` / `agenda`) não conhece HTML, requisições HTTP nem API do Telegram. As interfaces (`web`, `telegram_bot`) e os processos assíncronos (`celery`) atuam como **clientes/adaptadores** que consomem exclusivamente a camada `services.py`.

---

## 1. Divisão dos Apps e Módulos

| Diretório / App | Papel Arquitetural | O que contém e o que **NÃO** pode conter |
| :--- | :--- | :--- |
| **`config/`** | Infraestrutura Global | Configurações do Django (`settings.py`), roteamento raiz (`urls.py`), configuração do Celery (`celery.py`) e variáveis de ambiente. |
| **`usuarios/`** | Domínio de Identidade | Model customizado `Usuario` (`AbstractUser`), regras de conta/perfil (`services.py`) e telas/rotas de login, cadastro e perfil[cite: 3, 4]. |
| **`agenda/`** | Domínio Principal (Core) | Models (`Area`, `Evento`, `Tarefa`), exceções de domínio e **toda a lógica de negócio** em `services.py`[cite: 3, 4]. **Não contém** templates HTML nem lógica de Telegram. |
| **`web/`** | Adaptador de Interface Web | Views enxutas, formulários (`forms.py`), templates HTML e arquivos estáticos. Apenas valida entrada HTTP, chama `agenda/services.py` e devolve resposta. |
| **`telegram_bot/`** *(Fase futura)* | Adaptador de Interface Bot | Handlers de comandos (`/hoje`, `/tarefa`) e botões inline. Consome exatamente o mesmo `agenda/services.py` do site. |
| **`notificacoes/`** *(Fase futura)* | Worker Assíncrono (Celery) | Tarefas periódicas (`tasks.py`) do Celery Beat para lembretes globais, chamando `agenda/services.py` para consultar pendências[cite: 5]. |

---

## 2. Árvore de Diretórios do Repositório (`agenda-arretada`)

```text
agenda-arretada/
├── commands/                     # Guias pessoais de comandos Linux e Git (ignorado no .gitignore)[cite: 5]
│   ├── git.md
│   └── linux.md
├── docs/                         # Documentação arquitetural e regras do projeto
│   ├── 01_modelagem_e_regras.md
│   ├── 02_casos_de_uso_services.md
│   ├── 03_telas_e_rotas_web.md
│   └── 04_arquitetura_e_diretorios.md
├── config/                       # Núcleo de configuração do projeto Django
│   ├── __init__.py               # Carrega a instância do Celery ao iniciar o Django
│   ├── settings.py               # Configurações (AUTH_USER_MODEL, fuso horário, apps, DB)
│   ├── urls.py                   # Roteador principal delegando para 'usuarios' e 'web'
│   ├── celery.py                 # Configuração do broker (Redis) e workers (preparado para Fase 2+)
│   ├── asgi.py
│   └── wsgi.py
├── usuarios/                     # App 1: Gestão de Conta e Autenticação
│   ├── migrations/
│   ├── templates/usuarios/       # login.html, cadastro.html, perfil.html
│   ├── admin.py                  # Registro do Usuario no Django Admin
│   ├── forms.py                  # Formulários de cadastro, edição de perfil e senha
│   ├── models.py                 # Model Usuario (AbstractUser + campo telefone)[cite: 4]
│   ├── services.py               # criar_usuario, editar_perfil_usuario, alterar_senha_usuario[cite: 3]
│   ├── urls.py                   # Rotas /login/, /cadastro/, /logout/, /perfil/
│   └── views.py                  # Views finas conectando forms -> services
├── agenda/                       # App 2: Domínio Puro (Sem acoplamento visual)
│   ├── migrations/
│   ├── admin.py                  # Registro de Area, Evento e Tarefa para validação rápida
│   ├── exceptions.py             # Exceções de negócio (ex: ErroRegraNegocio, AreaDuplicadaError)
│   ├── models.py                 # Models: Area, Evento, Tarefa[cite: 4]
│   ├── services.py               # TODOS os casos de uso (Áreas, Eventos, Tarefas e Painéis)[cite: 3]
│   └── tests/                    # Testes unitários focados exclusivamente nos services
│       ├── test_areas.py
│       ├── test_eventos.py
│       ├── test_tarefas.py
│       └── test_paineis.py
├── web/                          # App 3: Camada de Apresentação Web (MVP 01)
│   ├── static/web/               # CSS e scripts leves
│   ├── templates/web/            # base.html, painel_hoje.html, painel_semanal.html, areas/, eventos/, tarefas/
│   ├── forms.py                  # Validação de formulários HTML (filtros e entrada de dados)
│   ├── urls.py                   # Rotas principais (/, /semana/, /areas/, /eventos/, /tarefas/)
│   └── views.py                  # Recebe request -> chama agenda.services -> renderiza template[cite: 5]
├── media/                        # Arquivos enviados pelos usuários (ignorado no .gitignore)[cite: 5]
├── .env                          # Segredos locais (SECRET_KEY, DEBUG, REDIS_URL) (ignorado no .gitignore)[cite: 5]
├── .env.example                  # Modelo de variáveis de ambiente para referência no Git
├── .gitignore
├── manage.py
└── requirements.txt