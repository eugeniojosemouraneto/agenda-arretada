# 📅 Agenda Arretada

> **Sistema pessoal de organização de áreas de contexto, compromissos e tarefas executáveis, construído com Python e Django sob princípios de Arquitetura Limpa e Monólito Modular.**

![Python](https://img.shields.io/badge/Python-3.12+-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Django](https://img.shields.io/badge/Django-6.1+-092E20?style=for-the-badge&logo=django&logoColor=white)
![Architecture](https://img.shields.io/badge/Arquitetura-Clean%20%26%20Modular-2563EB?style=for-the-badge)
![Status](https://img.shields.io/badge/Status-MVP%2001-10B981?style=for-the-badge)

---

## 🎯 Sobre o Projeto

O **Agenda Arretada** é uma aplicação *self-hosted* desenvolvida para centralizar a gestão da rotina pessoal — separando **Áreas de Contexto** (como Faculdade, Trabalho, Saúde e Projetos), **Eventos** com janela temporal definida (incluindo compromissos de múltiplos dias) e **Tarefas** acionáveis com controle de prioridade, prazo limite (*deadline*) ou *backlog* livre.

O sistema foi concebido desde o início para operar como um **Monólito Modular Orientado a Domínios**, garantindo que todas as regras de negócio residam isoladas na camada de serviços (`services/`). Essa decisão permite que a interface Web atual (MVP 01) e futuras interfaces — como um **Bot proativo no Telegram** e workers assíncronos de notificação via **Celery + Redis** — consumam exatamente os mesmos casos de uso sem duplicação de lógica.

---

## ✨ Funcionalidades Principais (MVP 01)

* **🔐 Gestão de Contas e Isolamento de Dados:**
  * Modelo de usuário customizado (`Usuario` estendendo `AbstractUser`) com e-mail único e telefone opcional.
  * Autenticação completa (`/login/`, `/cadastro/`, `/logout/`) e gerenciamento de perfil com troca segura de senha (`/perfil/`).
  * Isolamento estrito por proprietário em todas as consultas e operações de escrita.
* **🗂️ Áreas de Contexto:**
  * Organização de projetos e esferas da vida com identificação visual por cor hexadecimal (com sugestão automática de cores livres).
  * **Arquivamento idempotente:** oculta áreas encerradas das novas criações preservando o histórico completo.
  * **Exclusão atômica configurável:** opção segura de **desvincular** eventos e tarefas associados (`area = None`) ou **exclusão em cascata**.
* **🗓️ Eventos e Sobreposição Temporal:**
  * Registro de compromissos com data/hora de início e término, suporte a eventos de dia inteiro, local físico ou link de reunião e status de presença (`NAO_OCORREU`, `PARTICIPEI`, `FALTEI`, `CANCELADO`).
  * Cálculo inteligente de interseção de intervalos em UTC para exibir continuamente eventos que duram **múltiplos dias ou atravessam semanas**.
* **✅ Tarefas e Backlog:**
  * Gerenciamento de ações com níveis de prioridade (`BAIXA`, `MEDIA`, `ALTA`), prazo opcional (*backlog* sem data) e controle automático de timestamp de conclusão (`data_conclusao`).
  * Filtros combináveis por status, área, prioridade, tarefas atrasadas e sem prazo.
* **📊 Painéis de Execução e Planejamento:**
  * **Painel "Hoje" (`/`):** visão consolidada de tarefas atrasadas, eventos ativos no dia e tarefas com prazo para a data atual.
  * **Painel Semanal (`/semana/`):** visão de 7 dias com alternância entre *Próximos 7 dias* e *Semana Calendário (Segunda a Domingo)*.

---

## 🏗️ Arquitetura e Estrutura de Diretórios

O projeto adota um fluxo de dependência unidirecional inspirado na **Arquitetura Limpa**: a camada de apresentação (`web/`) conhece apenas os casos de uso (`agenda/services/` e `usuarios/services/`), enquanto o domínio desconhece detalhes de HTTP, formulários ou templates HTML.

```text
agenda-arretada/
├── docs/                         # Documentação arquitetural e especificação de regras
│   ├── 01_modelagem_e_regras.md
│   ├── 02_casos_de_uso_services.md
│   ├── 03_telas_e_rotas_web.md
│   └── 04_arquitetura_e_diretorios.md
├── config/                       # Configurações globais, rotas raiz, fuso horário e base Celery
│   ├── __init__.py
│   ├── celery.py
│   ├── settings.py
│   └── urls.py
├── usuarios/                     # [Domínio 1] Identidade, autenticação e gestão de conta
│   ├── admin/
│   ├── migrations/
│   ├── models/                   # Model Usuario (AbstractUser + telefone)
│   ├── services/                 # Casos de uso (criar_usuario, editar_perfil, alterar_senha)
│   ├── templates/usuarios/
│   ├── tests/                    # Testes unitários isolados
│   ├── forms.py
│   ├── urls.py
│   └── views.py
├── agenda/                       # [Domínio 2 - Core] Regras de negócio e persistência
│   ├── admin/
│   ├── migrations/
│   ├── models/                   # Models Area, Evento e Tarefa
│   ├── services/                 # Casos de uso de Áreas, Eventos, Tarefas e Painéis
│   ├── tests/                    # Testes unitários do domínio
│   └── exceptions.py             # Exceções de negócio desacopladas de protocolo
├── web/                          # [Adaptador Web] Interface HTML responsiva
│   ├── static/web/
│   ├── templates/web/
│   ├── forms.py
│   ├── urls.py
│   └── views.py
├── .env.example                  # Modelo de variáveis de ambiente
├── manage.py
└── requirements.txt
```

---

## ⚙️ Regras de Negócio e Decisões Técnicas

* **Fuso Horário e Persistência:** Todos os registros temporais são armazenados em **UTC** (`USE_TZ = True`) no banco de dados e convertidos dinamicamente para **`America/Sao_Paulo`** nas janelas de consulta e exibição.
* **Exceções de Domínio:** Erros de validação de negócio lançam exceções semânticas próprias (`RegraNegocioError`, `AreaDuplicadaError`, `PermissaoNegadaError`, `DataInvalidaError`, `RecursoNaoEncontradoError`), permitindo tratamento uniforme tanto na Web quanto em futuros clientes CLI/Bot.
* **Infraestrutura *Self-Hosted*:** Projetado para rodar em servidor Ubuntu local com acesso privado seguro via rede mesh **Tailscale** e firewall **UFW**, dispensando exposição pública de portas.

---

## 🚀 Como Executar Localmente

### Pré-requisitos
* Python 3.12 ou superior
* Git

### Passo a passo

1. **Clone o repositório:**
   ```bash
   git clone git@github.com:eugeniojosemouraneto/agenda-arretada.git
   cd agenda-arretada
   ```

2. **Crie e ative o ambiente virtual:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

3. **Instale as dependências:**
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

4. **Configure as variáveis de ambiente:**
   ```bash
   cp .env.example .env
   ```
   Edite o arquivo `.env` conforme necessário (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`).

5. **Aplique as migrações e crie um superusuário:**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Inicie o servidor de desenvolvimento:**
   ```bash
   python manage.py runserver
   ```
   Acesse no navegador: `http://127.0.0.1:8000/` (ou `/admin/` para o painel administrativo).

---

## 🧪 Testes Automatizados

O domínio da aplicação conta com suíte de testes unitários focada na validação das regras de negócio e isolamento entre contas. Para executar todos os testes:

```bash
python manage.py test -v 2
```

---

## 🗺️ Roadmap (Próximas Iterações)

* [ ] **Checklist de Sub-tarefas (`SubTarefa`):** Conclusão bidirecional automática entre tarefa principal e etapas internas.
* [ ] **Gestão Centralizada de Anexos (`Anexo`):** Upload e vínculo reutilizável de documentos entre Áreas, Eventos e Tarefas.
* [ ] **Bot no Telegram:** Captura rápida de tarefas/eventos, consulta de agenda (`/hoje`, `/semana`) e envio direto de arquivos.
* [ ] **Notificações Proativas (Celery + Redis):** Resumo matinal automático e lembretes inteligentes com registro anti-duplicidade (`RegistroNotificacao`).

---

## 📄 Licença

Este projeto é de uso pessoal e estudo arquitetural. Sinta-se à vontade para explorar a estrutura e as decisões de design documentadas na pasta `docs/`.

---

> **🤖 Declaração de Uso de Inteligência Artificial**  
> Este documento (`README.md`) foi estruturado e redigido com o auxílio de Inteligência Artificial (**Gemini 4 Neon**), ferramenta que também foi utilizada ao longo do desenvolvimento do projeto como apoio para esclarecer dúvidas de implementação e diagnosticar a causa de certos bugs e erros inesperados.