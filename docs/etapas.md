# 05 — Plano de Construção Sequencial — MVP 01

## Pontos a confirmar

* **Nomes de arquivos na documentação (Doc 4 vs. arquivos atuais):** No Doc 4 (seção 2), os arquivos na pasta `docs/` são listados como `01_modelagem_e_regras.md`, `02_casos_de_uso_services.md`, `03_telas_e_rotas_web.md` e `04_arquitetura_e_diretorios.md`, mas nos documentos fornecidos eles têm nomes diferentes (como `mvp 1 - modelagem de dados e regras de negocios_3.md`). Confirmar se devemos padronizar os nomes dentro de `docs/` conforme o Doc 4.
* **Configuração de Celery no MVP 01 (Doc 1 vs. Doc 4):** O Doc 1 (seção 4) e o Doc 4 (seção 1) colocam o worker assíncrono (`notificacoes/` / `RegistroNotificacao`) fora do escopo do MVP 01, mas o Doc 4 (seção 2) inclui `config/celery.py` e `__init__.py` carregando o Celery na árvore do MVP 01. Confirmar se `config/celery.py` deve ficar apenas como arquivo placeholder/preparação ou ser omitido até a Fase 2.
* **Padrão de autenticação de sessão (`/login/` e `/logout/`):** O Doc 3 (seção 1) define as rotas `/login/` e `/logout/` usando autenticação de sessão do `Usuario`, mas o Doc 2 (seção 1) não especifica funções dedicadas de login/logout em `usuarios/services.py` (pois o Django fornece `AuthenticationForm` / `LoginView` / `LogoutView` nativos). Confirmar se serão usadas as views/forms padrão do Django para login/logout.
* **Confirmação na exclusão de Evento e Tarefa:** No Doc 3 (seção 1), `excluir_evento` e `excluir_tarefa` são rotas `POST` diretas (diferente de `excluir_area`, que possui tela/modal dedicada para escolha entre desvincular ou cascata). Confirmar se eventos e tarefas terão confirmação apenas via diálogo simples no frontend antes do `POST`.

---

## Macro etapas

* **M1** | Configuração Base e Estrutura do Projeto | Criar a árvore de diretórios modular, variáveis de ambiente e configuração inicial do Django com fuso horário e apps registrados | Doc 4
* **M2** | Domínio de Identidade (`usuarios` — Models, Admin e Services) | Implementar o model customizado `Usuario`, registro no Admin e casos de uso de conta/perfil | Doc 1, Doc 2, Doc 4
* **M3** | Domínio Principal (`agenda` — Models, Exceções e Admin) | Implementar os models `Area`, `Evento` e `Tarefa`, exceções de domínio e registro no Admin | Doc 1, Doc 4
* **M4** | Camada de Serviços (`agenda/services.py`) | Implementar todas as regras de negócio e casos de uso de Áreas, Eventos, Tarefas e Painéis | Doc 1, Doc 2, Doc 4
* **M5** | Testes Unitários do Domínio (`agenda/tests/`) | Validar todas as regras de negócio (RN01 a RN05) e consultas temporais isoladas da camada web | Doc 1, Doc 2, Doc 4
* **M6** | Interface Web: Autenticação e Perfil (`usuarios`) | Construir formulários, views, rotas e templates de login, cadastro, logout e edição de perfil/senha | Doc 2, Doc 3, Doc 4
* **M7** | Interface Web: Layout Base e Painéis Principais (`web`) | Criar o template base responsivo e as telas de Painel "Hoje" e Painel Semanal | Doc 2, Doc 3, Doc 4
* **M8** | Interface Web: Gestão de Áreas (`web`) | Construir CRUD completo de Áreas, arquivamento e tela de confirmação com dupla opção de exclusão | Doc 1, Doc 2, Doc 3, Doc 4
* **M9** | Interface Web: Gestão de Eventos e Tarefas (`web`) | Construir listagens filtráveis, formulários de criação/edição e ações rápidas de status e exclusão | Doc 1, Doc 2, Doc 3, Doc 4

---

## Mini etapas sequenciais

### M1 — Configuração Base e Estrutura do Projeto

* [ ] **ID:** M1.1
* **Título:** Estruturar diretórios de documentação e arquivos de ambiente
* **Ação:** Organizar os 4 documentos de planejamento dentro da pasta `docs/` seguindo a nomenclatura padrão e criar o arquivo `.env.example` com as variáveis de ambiente esperadas (`SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`).
* **Arquivos:** `docs/01_modelagem_e_regras.md`, `docs/02_casos_de_uso_services.md`, `docs/03_telas_e_rotas_web.md`, `docs/04_arquitetura_e_diretorios.md`, `.env.example`
* **Origem:** Doc 4, seção 2
* **Critério de conclusão:** Todos os documentos arquiteturais estão versionados em `docs/` e `.env.example` está disponível na raiz do repositório sem expor segredos.
* **Commit sugerido:** `docs: organiza documentacao arquitetural e adiciona .env.example`
* **Depende de:** nenhuma

* [ ] **ID:** M1.2
* **Título:** Criar apps modulares (`usuarios`, `agenda`, `web`) e estrutura de pastas
* **Ação:** Criar os três apps Django (`usuarios`, `agenda`, `web`) e preparar os diretórios internos de templates, arquivos estáticos e testes unitários previstos na arquitetura.
* **Arquivos:** `usuarios/`, `agenda/`, `web/`, `agenda/tests/__init__.py`
* **Origem:** Doc 4, seções 1 e 2
* **Critério de conclusão:** Os três diretórios de apps existem na raiz do projeto com seus arquivos padrão gerados pelo `manage.py startapp`.
* **Commit sugerido:** `chore: cria apps modulares usuarios, agenda e web`
* **Depende de:** M1.1

* **ID:** M1.3
* **Título:** Configurar `settings.py` com apps, fuso horário e preparação de `AUTH_USER_MODEL`
* **Ação:** Registrar `usuarios`, `agenda` e `web` em `INSTALLED_APPS`, configurar `LANGUAGE_CODE = 'pt-br'`, `TIME_ZONE = 'America/Sao_Paulo'`, `USE_TZ = True`, `MEDIA_ROOT`/`MEDIA_URL` e preparar a base do Celery em `config/`.
* **Arquivos:** `config/settings.py`, `config/celery.py`, `config/__init__.py`
* **Origem:** Doc 1, seção 3 (RN04); Doc 4, seções 1 e 2
* **Critério de conclusão:** O projeto Django carrega as configurações sem erros de sintaxe e reconhece os três apps registrados.
* **Commit sugerido:** `chore(config): configura apps instalados, fuso horario e base do projeto`
* **Depende de:** M1.2

---

### M2 — Domínio de Identidade (`usuarios` — Models, Admin e Services)

* **ID:** M2.1
* **Título:** Implementar model customizado `Usuario` e ativar `AUTH_USER_MODEL`
* **Ação:** Criar a classe `Usuario` herdando de `AbstractUser` com o campo adicional `telefone` (opcional) e `email` único, apontando `AUTH_USER_MODEL = 'usuarios.Usuario'` no `settings.py` antes da primeira migração.
* **Arquivos:** `usuarios/models.py`, `config/settings.py`
* **Origem:** Doc 1, seção 2.1; Doc 4, seções 1 e 2
* **Critério de conclusão:** `python manage.py makemigrations usuarios` gera a migração inicial do modelo `Usuario` sem erros.
* **Commit sugerido:** `feat(usuarios): cria model customizado Usuario com campo telefone`
* **Depende de:** M1.3

* **ID:** M2.2
* **Título:** Configurar Django Admin para `Usuario` e executar migrações iniciais
* **Ação:** Registrar `Usuario` no `usuarios/admin.py` estendendo `UserAdmin` para exibir e editar o campo `telefone`, aplicar as migrações iniciais no banco e criar um superusuário de teste.
* **Arquivos:** `usuarios/admin.py`, `usuarios/migrations/0001_initial.py`
* **Origem:** Doc 1, seção 2.1; Doc 4, seção 2
* **Critério de conclusão:** Banco de dados migrado com sucesso e login no `/admin/` funcionando com exibição do campo `telefone`.
* **Commit sugerido:** `feat(usuarios): registra Usuario no Django Admin e aplica migracao inicial`
* **Depende de:** M2.1

* **ID:** M2.3
* **Título:** Implementar casos de uso de conta em `usuarios/services.py`
* **Ação:** Implementar as funções `criar_usuario`, `editar_perfil_usuario` e `alterar_senha_usuario` com validação de unicidade de `username`/`email`, criptografia de senha e normalização básica do `telefone`.
* **Arquivos:** `usuarios/services.py`
* **Origem:** Doc 1, seção 3 (RN05); Doc 2, seção 1; Doc 4, seção 2
* **Critério de conclusão:** As três funções podem ser importadas e executadas via `python manage.py shell` criando, editando e alterando senha de um `Usuario`.
* **Commit sugerido:** `feat(usuarios): implementa servicos de criacao, edicao de perfil e troca de senha`
* **Depende de:** M2.2

---

### M3 — Domínio Principal (`agenda` — Models, Exceções e Admin)

* **ID:** M3.1
* **Título:** Criar exceções de domínio da aplicação `agenda`
* **Ação:** Definir a hierarquia de exceções de negócio em `agenda/exceptions.py` (como `RegraNegocioError`, `AreaDuplicadaError`, `PermissaoNegadaError`, `DataInvalidaError`) para desacoplar erros de regra das camadas HTTP e Bot.
* **Arquivos:** `agenda/exceptions.py`
* **Origem:** Doc 4, seções 2 e 3
* **Critério de conclusão:** Módulo `agenda/exceptions.py` importável e pronto para ser utilizado pelos serviços.
* **Commit sugerido:** `feat(agenda): define excecoes de dominio para regras de negocio`
* **Depende de:** M1.3

* **ID:** M3.2
* **Título:** Implementar models `Area`, `Evento` e `Tarefa`
* **Ação:** Criar os modelos `Area`, `Evento` e `Tarefa` em `agenda/models.py` com todos os campos, escolhas (`choices`), chaves estrangeiras para `Usuario` (`CASCADE`) e `Area` (`SET_NULL`), e restrição de unicidade de nome de área por usuário.
* **Arquivos:** `agenda/models.py`
* **Origem:** Doc 1, seções 1, 2.2, 2.3, 2.4 e 3 (RN05); Doc 4, seção 2
* **Critério de conclusão:** `python manage.py makemigrations agenda` e `migrate` criam as tabelas no banco de dados sem avisos ou erros.
* **Commit sugerido:** `feat(agenda): implementa models Area, Evento e Tarefa`
* **Depende de:** M2.2

* **ID:** M3.3
* **Título:** Registrar `Area`, `Evento` e `Tarefa` no Django Admin
* **Ação:** Configurar as classes `ModelAdmin` em `agenda/admin.py` com filtros por usuário, status, área e busca por nome para permitir inspeção e validação rápida dos dados.
* **Arquivos:** `agenda/admin.py`, `agenda/migrations/0001_initial.py`
* **Origem:** Doc 1, seção 2; Doc 4, seção 2
* **Critério de conclusão:** Os modelos `Area`, `Evento` e `Tarefa` aparecem no painel `/admin/` permitindo criar e visualizar registros de teste.
* **Commit sugerido:** `feat(agenda): registra Area, Evento e Tarefa no Django Admin`
* **Depende de:** M3.2

---

### M4 — Camada de Serviços (`agenda/services.py`)

* **ID:** M4.1
* **Título:** Implementar casos de uso de `Area` em `agenda/services.py`
* **Ação:** Implementar `criar_area`, `editar_area`, `arquivar_area`, `desarquivar_area`, `excluir_area` (com opções de desvincular ou exclusão em cascata dentro de `transaction.atomic`) e `listar_areas` respeitando o isolamento por `usuario`.
* **Arquivos:** `agenda/services.py`
* **Origem:** Doc 1, seção 3 (RN01, RN03, RN05); Doc 2, seção 2
* **Critério de conclusão:** Todas as operações de área funcionam via `shell` respeitando unicidade por usuário, idempotência no arquivamento e os dois modos de exclusão.
* **Commit sugerido:** `feat(agenda): implementa casos de uso de Area na camada de servicos`
* **Depende de:** M3.1, M3.2

* **ID:** M4.2
* **Título:** Implementar casos de uso de `Evento` em `agenda/services.py`
* **Ação:** Implementar `criar_evento`, `editar_evento`, `alterar_status_evento`, `excluir_evento` e `listar_eventos` (incluindo validação de `data_fim >= data_inicio`, bloqueio de área arquivada e filtro de sobreposição de período para eventos multi-dias/multi-semanas).
* **Arquivos:** `agenda/services.py`
* **Origem:** Doc 1, seção 3 (RN03, RN04, RN05); Doc 2, seção 3
* **Critério de conclusão:** Eventos pontuais e de múltiplos dias são criados, validados e filtrados corretamente via `shell`.
* **Commit sugerido:** `feat(agenda): implementa casos de uso de Evento e filtro de sobreposicao`
* **Depende de:** M4.1

* **ID:** M4.3
* **Título:** Implementar casos de uso de `Tarefa` em `agenda/services.py`
* **Ação:** Implementar `criar_tarefa`, `editar_tarefa`, `alterar_status_tarefa` (preenchendo ou limpando `data_conclusao` automaticamente), `excluir_tarefa` e `listar_tarefas` (com filtros de ativas, atrasadas, sem prazo e ordenação por prazo e prioridade).
* **Arquivos:** `agenda/services.py`
* **Origem:** Doc 1, seção 3 (RN01, RN02, RN03, RN05); Doc 2, seção 4
* **Critério de conclusão:** A mudança de status de tarefa atualiza `data_conclusao` conforme RN01 e a listagem ordena pendências com tarefas sem prazo ao final.
* **Commit sugerido:** `feat(agenda): implementa casos de uso de Tarefa na camada de servicos`
* **Depende de:** M4.1

* **ID:** M4.4
* **Título:** Implementar consultas combinadas de painéis (`obter_resumo_do_dia` e `obter_resumo_semanal`)
* **Ação:** Implementar `obter_resumo_do_dia` e `obter_resumo_semanal` (modos `PROXIMOS_7_DIAS` e `CALENDARIO`) convertendo janelas de `America/Sao_Paulo` para UTC e agregando eventos sobrepostos, tarefas do período e tarefas atrasadas.
* **Arquivos:** `agenda/services.py`
* **Origem:** Doc 1, seção 3 (RN04, RN05); Doc 2, seção 5
* **Critério de conclusão:** Ambas as funções retornam dicionários estruturados com os blocos corretos respeitando o fuso de Brasília e eventos multi-dias/multi-semanas.
* **Commit sugerido:** `feat(agenda): implementa consultas combinadas para paineis diario e semanal`
* **Depende de:** M4.2, M4.3

---

### M5 — Testes Unitários do Domínio (`agenda/tests/`)

* **ID:** M5.1
* **Título:** Criar testes unitários para os serviços de `Area` e `Evento`
* **Ação:** Escrever testes automatizados em `test_areas.py` e `test_eventos.py` cobrindo isolamento entre usuários, unicidade de área, arquivamento, exclusão com desvínculo vs. cascata, validação de `data_fim` e sobreposição de eventos.
* **Arquivos:** `agenda/tests/test_areas.py`, `agenda/tests/test_eventos.py`
* **Origem:** Doc 1, seção 3; Doc 2, seções 2 e 3; Doc 4, seção 2
* **Critério de conclusão:** `python manage.py test agenda.tests.test_areas agenda.tests.test_eventos` executa e passa 100%.
* **Commit sugerido:** `test(agenda): adiciona testes unitarios para servicos de Area e Evento`
* **Depende de:** M4.2

* **ID:** M5.2
* **Título:** Criar testes unitários para os serviços de `Tarefa` e Painéis
* **Ação:** Escrever testes automatizados em `test_tarefas.py` e `test_paineis.py` validando preenchimento/limpeza de `data_conclusao`, ordenação de backlog, conversão de fuso horário e agregação diária/semanal com eventos multi-semanas.
* **Arquivos:** `agenda/tests/test_tarefas.py`, `agenda/tests/test_paineis.py`
* **Origem:** Doc 1, seção 3; Doc 2, seções 4 e 5; Doc 4, seção 2
* **Critério de conclusão:** `python manage.py test agenda` executa toda a suíte de testes do domínio sem falhas.
* **Commit sugerido:** `test(agenda): adiciona testes unitarios para servicos de Tarefa e paineis`
* **Depende de:** M4.4, M5.1

---

### M6 — Interface Web: Autenticação e Perfil (`usuarios`)

* **ID:** M6.1
* **Título:** Criar formulários e views de autenticação e perfil em `usuarios`
* **Ação:** Implementar formulários em `usuarios/forms.py` e views finas em `usuarios/views.py` para `/login/`, `/cadastro/`, `/logout/` e `/perfil/` (conectando `criar_usuario`, `editar_perfil_usuario` e `alterar_senha_usuario`), além de configurar `LOGIN_URL` e `LOGIN_REDIRECT_URL`.
* **Arquivos:** `usuarios/forms.py`, `usuarios/views.py`, `config/settings.py`
* **Origem:** Doc 2, seção 1; Doc 3, seções 1 e 2 (Tela 6); Doc 4, seção 2
* **Critério de conclusão:** Views e formulários criados e importáveis sem erros, delegando persistência ao `usuarios/services.py`.
* **Commit sugerido:** `feat(usuarios): cria formularios e views de autenticacao e perfil`
* **Depende de:** M2.3

* **ID:** M6.2
* **Título:** Configurar rotas de `usuarios` e criar templates de login, cadastro e perfil
* **Ação:** Mapear `/login/`, `/cadastro/`, `/logout/` e `/perfil/` em `usuarios/urls.py` e `config/urls.py`, e criar os templates HTML correspondentes com suporte a mensagens flash.
* **Arquivos:** `usuarios/urls.py`, `config/urls.py`, `usuarios/templates/usuarios/login.html`
* **Origem:** Doc 3, seções 1, 2 (Tela 6) e 3; Doc 4, seção 2
* **Critério de conclusão:** Fluxo completo de login e redirecionamento acessível pelo navegador.
* **Commit sugerido:** `feat(usuarios): adiciona rotas e template de login`
* **Depende de:** M6.1

* **ID:** M6.3
* **Título:** Criar templates HTML de cadastro e edição de perfil/senha
* **Ação:** Criar os templates `cadastro.html` e `perfil.html` contendo o formulário de dados pessoais (nome, sobrenome, e-mail, telefone) e a seção separada de troca de senha.
* **Arquivos:** `usuarios/templates/usuarios/cadastro.html`, `usuarios/templates/usuarios/perfil.html`
* **Origem:** Doc 3, seções 1 e 2 (Tela 6); Doc 4, seção 2
* **Critério de conclusão:** Usuário consegue criar nova conta, editar telefone/dados pessoais e alterar senha pela interface web.
* **Commit sugerido:** `feat(usuarios): cria templates de cadastro e edicao de perfil`
* **Depende de:** M6.2

---

### M7 — Interface Web: Layout Base e Painéis Principais (`web`)

* **ID:** M7.1
* **Título:** Criar template base responsivo e estilos globais em `web`
* **Ação:** Criar `base.html` com barra de navegação global (`Hoje`, `Semana`, `Tarefas`, `Eventos`, `Áreas`), botões rápidos (`+ Tarefa`, `+ Evento`), menu do usuário, área de mensagens flash e folha de estilos leve responsiva.
* **Arquivos:** `web/templates/web/base.html`, `web/static/web/style.css`
* **Origem:** Doc 3, seções 2 (Layout Base) e 3; Doc 4, seção 2
* **Critério de conclusão:** Template base renderiza corretamente em desktop e mobile com exibição de mensagens flash e navegação estruturada.
* **Commit sugerido:** `feat(web): cria template base responsivo e estilos globais`
* **Depende de:** M6.2

* **ID:** M7.2
* **Título:** Implementar Painel "Hoje" (`/`) e Painel Semanal (`/semana/`)
* **Ação:** Criar as views `painel_hoje` e `painel_semanal` em `web/views.py`, registrar suas rotas em `web/urls.py` e `config/urls.py`, e criar os templates `painel_hoje.html` e `painel_semanal.html` consumindo os serviços de resumo.
* **Arquivos:** `web/views.py`, `web/urls.py`, `config/urls.py`
* **Origem:** Doc 2, seção 5; Doc 3, seções 1 e 2 (Telas 1 e 2); Doc 4, seção 2
* **Critério de conclusão:** Rotas `/` e `/semana/` respondem para usuários autenticados invocando `obter_resumo_do_dia` e `obter_resumo_semanal`.
* **Commit sugerido:** `feat(web): implementa views e rotas dos paineis Hoje e Semanal`
* **Depende de:** M4.4, M7.1

* **ID:** M7.3
* **Título:** Criar templates HTML dos painéis "Hoje" e "Semanal"
* **Ação:** Implementar `painel_hoje.html` (com blocos de atrasadas, eventos ativos multi-dias e tarefas do dia) e `painel_semanal.html` (com alternância entre *Próximos 7 dias* e *Semana Calendário* e navegação entre semanas).
* **Arquivos:** `web/templates/web/painel_hoje.html`, `web/templates/web/painel_semanal.html`
* **Origem:** Doc 3, seção 2 (Telas 1 e 2); Doc 4, seção 2
* **Critério de conclusão:** Ambas as telas exibem dados reais no fuso de Brasília e permitem navegar entre datas e modos de semana.
* **Commit sugerido:** `feat(web): cria templates dos paineis Hoje e Semanal`
* **Depende de:** M7.2

---

### M8 — Interface Web: Gestão de Áreas (`web`)

* **ID:** M8.1
* **Título:** Implementar formulários, views e rotas de gestão de `Area`
* **Ação:** Criar `AreaForm` em `web/forms.py`, implementar as views `lista_areas`, `criar_area`, `editar_area`, `alternar_arquivo_area` (`POST`) e `excluir_area` (com escolha entre desvincular ou cascata) em `web/views.py`, e registrá-las em `web/urls.py`.
* **Arquivos:** `web/forms.py`, `web/views.py`, `web/urls.py`
* **Origem:** Doc 1, seção 3 (RN03); Doc 2, seção 2; Doc 3, seções 1, 2 (Tela 5) e 3
* **Critério de conclusão:** Todas as rotas `/areas/...` estão mapeadas e delegam as operações aos casos de uso de `Area` em `agenda/services.py`.
* **Commit sugerido:** `feat(web): implementa views, formularios e rotas para gestao de Areas`
* **Depende de:** M4.1, M7.2

* **ID:** M8.2
* **Título:** Criar templates HTML de listagem, formulário e confirmação de exclusão de `Area`
* **Ação:** Criar os templates de listagem (abas Ativas e Arquivadas com faixa de cor), formulário de criação/edição e tela de confirmação de exclusão exibindo contagem de itens vinculados e as duas opções de exclusão.
* **Arquivos:** `web/templates/web/areas/lista_areas.html`, `web/templates/web/areas/form_area.html`, `web/templates/web/areas/confirmar_exclusao_area.html`
* **Origem:** Doc 1, seção 3 (RN03); Doc 3, seção 2 (Tela 5); Doc 4, seção 2
* **Critério de conclusão:** Fluxo completo de criar, editar, arquivar/desarquivar e excluir área (nos dois modos) funciona pelo navegador com feedback flash.
* **Commit sugerido:** `feat(web): cria templates de listagem, formulario e exclusao de Areas`
* **Depende de:** M8.1

---

### M9 — Interface Web: Gestão de Eventos e Tarefas (`web`)

* **ID:** M9.1
* **Título:** Implementar formulários, views e rotas de gestão de `Evento`
* **Ação:** Criar `EventoForm` em `web/forms.py` (filtrando apenas áreas ativas do usuário), implementar `lista_eventos`, `criar_evento`, `editar_evento`, `alterar_status_evento` (`POST`) e `excluir_evento` (`POST`) em `web/views.py`, e registrá-las em `web/urls.py`.
* **Arquivos:** `web/forms.py`, `web/views.py`, `web/urls.py`
* **Origem:** Doc 1, seção 3 (RN03, RN04); Doc 2, seção 3; Doc 3, seções 1, 2 (Tela 4) e 3
* **Critério de conclusão:** Todas as rotas `/eventos/...` respondem e aplicam as validações de data e área ativa via `agenda/services.py`.
* **Commit sugerido:** `feat(web): implementa views, formularios e rotas para gestao de Eventos`
* **Depende de:** M4.2, M8.1

* **ID:** M9.2
* **Título:** Criar templates HTML de listagem e formulário de `Evento`
* **Ação:** Criar `lista_eventos.html` (com filtros de período, área e status, exibição de links clicáveis e ações rápidas de presença) e `form_evento.html` para criação e edição de eventos.
* **Arquivos:** `web/templates/web/eventos/lista_eventos.html`, `web/templates/web/eventos/form_evento.html`
* **Origem:** Doc 3, seções 2 (Tela 4) e 3; Doc 4, seção 2
* **Critério de conclusão:** Usuário consegue listar, filtrar, criar, editar, alterar status e excluir eventos pela interface web.
* **Commit sugerido:** `feat(web): cria templates de listagem e formulario de Eventos`
* **Depende de:** M9.1

* **ID:** M9.3
* **Título:** Implementar formulários, views e rotas de gestão de `Tarefa`
* **Ação:** Criar `TarefaForm` em `web/forms.py` (filtrando apenas áreas ativas do usuário), implementar `lista_tarefas`, `criar_tarefa`, `editar_tarefa`, `alterar_status_tarefa` (`POST`) e `excluir_tarefa` (`POST`) em `web/views.py`, e registrá-las em `web/urls.py`.
* **Arquivos:** `web/forms.py`, `web/views.py`, `web/urls.py`
* **Origem:** Doc 1, seção 3 (RN01, RN02, RN03); Doc 2, seção 4; Doc 3, seções 1, 2 (Tela 3) e 3
* **Critério de conclusão:** Todas as rotas `/tarefas/...` respondem e delegam criação, filtros e mudanças de status ao `agenda/services.py`.
* **Commit sugerido:** `feat(web): implementa views, formularios e rotas para gestao de Tarefas`
* **Depende de:** M4.3, M9.1

* **ID:** M9.4
* **Título:** Criar templates HTML de listagem e formulário de `Tarefa`
* **Ação:** Criar `lista_tarefas.html` (com abas de status, filtros combináveis de área, prioridade, atrasadas e sem prazo, e botões rápidos de conclusão) e `form_tarefa.html` para criação e edição de tarefas.
* **Arquivos:** `web/templates/web/tarefas/lista_tarefas.html`, `web/templates/web/tarefas/form_tarefa.html`
* **Origem:** Doc 3, seções 2 (Tela 3) e 3; Doc 4, seção 2
* **Critério de conclusão:** Fluxo completo de gerenciamento de tarefas e integração com os botões rápidos dos painéis "Hoje" e "Semanal" funcionando de ponta a ponta.
* **Commit sugerido:** `feat(web): cria templates de listagem e formulario de Tarefas`
* **Depende de:** M7.3, M9.3

---

## Resumo final

* **Total de macro etapas:** 9 (M1 a M9)
* **Total de mini etapas:** 24 (M1.1 a M9.4)