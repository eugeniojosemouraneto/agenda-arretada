# 03 — Telas, Rotas e Fluxos Web — MVP 01

> **Escopo Visual do MVP 01:** Interface web funcional, limpa e responsiva (para uso no computador e no celular ou tablet via navegador/Tailscale), onde **toda view apenas valida a requisição e delega a lógica para `services.py`**[cite: 3, 6].

---

## 1. Mapa de Rotas (`urls.py`)

### Autenticação e Conta (`Usuario`)
| Rota (URL) | Nome da Rota | Acesso | Função / Serviço Acionado |
| :--- | :--- | :---: | :--- |
| `/login/` | `login` | Público | Autenticação de sessão do `Usuario`. |
| `/cadastro/` | `cadastro` | Público | Tela de criação de conta (`criar_usuario`). |
| `/logout/` | `logout` | Logado | Encerra a sessão atual. |
| `/perfil/` | `perfil` | Logado | Edição de dados pessoais e telefone (`editar_perfil_usuario`) + alteração de senha (`alterar_senha_usuario`)[cite: 3]. |

### Painéis Principais
| Rota (URL) | Nome da Rota | Acesso | Função / Serviço Acionado |
| :--- | :--- | :---: | :--- |
| `/` | `painel_hoje` | Logado | Tela inicial. Exibe o resumo do dia (`obter_resumo_do_dia`)[cite: 3]. |
| `/semana/` | `painel_semanal` | Logado | Visão semanal (`obter_resumo_semanal`), alternando entre *Próximos 7 dias* e *Semana Calendário*[cite: 3]. |

### Gestão de `Area`
| Rota (URL) | Nome da Rota | Acesso | Função / Serviço Acionado |
| :--- | :--- | :---: | :--- |
| `/areas/` | `lista_areas` | Logado | Lista áreas ativas e aba de arquivadas (`listar_areas`)[cite: 3]. |
| `/areas/nova/` | `criar_area` | Logado | Formulário de criação (`criar_area`)[cite: 3]. |
| `/areas/<id>/editar/` | `editar_area` | Logado | Formulário de edição (`editar_area`)[cite: 3]. |
| `/areas/<id>/arquivar/` | `alternar_arquivo_area` | Logado (POST) | Arquiva ou desarquiva (`arquivar_area` / `desarquivar_area`)[cite: 3]. |
| `/areas/<id>/excluir/` | `excluir_area` | Logado | Tela/Modal de confirmação com escolha entre **desvincular** ou **excluir itens vinculados** (`excluir_area`)[cite: 3]. |

### Gestão de `Evento`
| Rota (URL) | Nome da Rota | Acesso | Função / Serviço Acionado |
| :--- | :--- | :---: | :--- |
| `/eventos/` | `lista_eventos` | Logado | Listagem filtrável por período, área e status (`listar_eventos`)[cite: 3]. |
| `/eventos/novo/` | `criar_evento` | Logado | Formulário de criação (`criar_evento`)[cite: 3]. |
| `/eventos/<id>/editar/` | `editar_evento` | Logado | Formulário de edição (`editar_evento`)[cite: 3]. |
| `/eventos/<id>/status/` | `alterar_status_evento` | Logado (POST) | Ação rápida para marcar `PARTICIPEI`, `FALTEI`, `CANCELADO` ou `NAO_OCORREU` (`alterar_status_evento`)[cite: 3]. |
| `/eventos/<id>/excluir/` | `excluir_evento` | Logado (POST) | Exclui o evento (`excluir_evento`)[cite: 3]. |

### Gestão de `Tarefa`
| Rota (URL) | Nome da Rota | Acesso | Função / Serviço Acionado |
| :--- | :--- | :---: | :--- |
| `/tarefas/` | `lista_tarefas` | Logado | Listagem filtrável por área, status, prioridade, atrasadas e sem prazo (`listar_tarefas`)[cite: 3]. |
| `/tarefas/nova/` | `criar_tarefa` | Logado | Formulário de criação (`criar_tarefa`)[cite: 3]. |
| `/tarefas/<id>/editar/` | `editar_tarefa` | Logado | Formulário de edição (`editar_tarefa`)[cite: 3]. |
| `/tarefas/<id>/status/` | `alterar_status_tarefa` | Logado (POST) | Ação rápida para alternar `PENDENTE`, `EM_ANDAMENTO`, `CONCLUIDA` ou `NAO_CONCLUIDA` (`alterar_status_tarefa`)[cite: 3]. |
| `/tarefas/<id>/excluir/` | `excluir_tarefa` | Logado (POST) | Exclui a tarefa (`excluir_tarefa`)[cite: 3]. |

---

## 2. Estrutura Visual das Telas Principais

### Layout Base (Barra de Navegação Global)
Todas as telas autenticadas compartilham um menu superior/lateral enxuto com:
* **Links de Navegação:** `Hoje` | `Semana` | `Tarefas` | `Eventos` | `Áreas`
* **Botões de Ação Rápida:** `+ Tarefa` e `+ Evento` (acessíveis de qualquer tela).
* **Menu do Usuário:** Nome do usuário logado $\rightarrow$ `Meu Perfil` e `Sair`.

---

### Tela 1: Painel "Hoje" (`/`)
Focada em execução imediata do dia atual (com seletor opcional para navegar para *Ontem* / *Amanhã* ou escolher uma data específica):
1. **Cabeçalho do Dia:** Data atual formatada (fuso Brasília) + botões `+ Nova Tarefa` e `+ Novo Evento`[cite: 3, 4].
2. **Bloco de Atenção — Tarefas Atrasadas** *(exibido apenas se houver itens)*:
   * Destaque visual discreto em vermelho/âmbar.
   * Mostra título, etiqueta colorida da `Area`, prazo vencido e botão rápido `[Concluir]`[cite: 3, 4].
3. **Bloco de Compromissos — Eventos Ativos Hoje:**
   * Lista eventos do dia em ordem cronológica[cite: 3].
   * Eventos que duram vários dias exibem uma tag indicativa (ex: *Em andamento — até 30/11*)[cite: 3].
   * Exibe horário (ou tag *Dia inteiro*), cor/nome da `Area`, `local_ou_link` e botões rápidos de presença: `[Participei]` `[Faltei]` `[Cancelar]`[cite: 3, 4].
4. **Bloco de Ações — Tarefas para Hoje:**
   * Lista tarefas com `data_encerramento` hoje, ordenadas por prioridade (`ALTA`, `MEDIA`, `BAIXA`)[cite: 3, 4].
   * Botões rápidos: `[Em andamento]`, `[Concluir]` e `[Não concluída]`[cite: 3, 4].

---

### Tela 2: Painel Semanal (`/semana/`)
Focada em visão de carga da semana e planejamento de médio prazo:
* **Controles no Topo:**
  * Alternador de visão: **Próximos 7 dias** vs. **Semana Calendário (Seg–Dom)**[cite: 3].
  * Navegação `< Semana Anterior` | `Semana Atual` | `Próxima Semana >`.
* **Exibição por Dia da Semana (7 blocos/colunas):**
  * Cada dia mostra os **Eventos ativos naquela data** (incluindo eventos que atravessam mais de uma semana, aparecendo continuamente nos dias em que estão ocorrendo) e as **Tarefas com prazo naquele dia**[cite: 3].
* **Bloco Lateral/Inferior de Atrasadas:** Tarefas vencidas antes do início da semana analisada[cite: 3].

---

### Tela 3: Lista de Tarefas (`/tarefas/`)
Visão completa para gerenciar pendências, histórico e tarefas sem prazo (*backlog*):
* **Barra de Filtros:**
  * Filtro rápido por abas: `Ativas` (Pendente + Em andamento) | `Concluídas` | `Não concluídas` | `Todas`[cite: 3, 4].
  * Filtros combináveis: **Área**, **Prioridade** e caixa de seleção **Apenas sem prazo** / **Apenas atrasadas**[cite: 3].
* **Cartões / Linhas da Lista:**
  * Indicador visual de prioridade, título, etiqueta colorida da `Area`, prazo (`data_encerramento` ou *"Sem prazo"*), `data_conclusao` (quando concluída) e ações de status, editar e excluir[cite: 3, 4].

---

### Tela 4: Lista de Eventos (`/eventos/`)
* **Barra de Filtros:**
  * Período (`data_inicial` e `data_final`), **Área** e **Status** (`NAO_OCORREU`, `PARTICIPEI`, `FALTEI`, `CANCELADO`)[cite: 3, 4].
  * Por padrão, exibe a partir da data atual para frente, com opção de visualizar eventos passados.
* **Lista Cronológica:**
  * Mostra data/hora de início e fim, tag de `dia_inteiro`, `Area`, `local_ou_link` (clicável se for URL), status atual e botões de edição/exclusão[cite: 3, 4].

---

### Tela 5: Gestão de Áreas (`/areas/` e `/areas/<id>/excluir/`)
* **Listagem (`/areas/`):**
  * Abas: **Áreas Ativas** e **Áreas Arquivadas**[cite: 3].
  * Cada cartão exibe a faixa com a `cor` da área, `nome`, `descricao` resumida e botões: `Editar`, `Arquivar` (ou `Desarquivar`) e `Excluir`[cite: 3, 4].
* **Confirmação de Exclusão (`/areas/<id>/excluir/`):**
  * Exibe quantos `Evento`s e `Tarefa`s estão vinculados àquela área e apresenta duas opções explícitas (RN03)[cite: 3, 4]:
    1. **Excluir apenas a área** (mantém eventos e tarefas no sistema com área vazia — *opção pré-selecionada*)[cite: 3, 4].
    2. **Excluir a área e todos os eventos e tarefas vinculados** (*destacada em vermelho como ação irreversível*)[cite: 3, 4].

---

### Tela 6: Perfil do Usuário (`/perfil/`)
* **Formulário de Dados Pessoais:** Edição de `first_name`, `last_name`, `email` e `telefone` (com máscara/placeholder simples, sem exigir verificação neste MVP)[cite: 3, 4].
* **Seção de Segurança:** Formulário separado na mesma página para troca de senha (`senha_atual`, `nova_senha`, `confirmar_nova_senha`)[cite: 3].

---

## 3. Regras de Interface e Experiência (UX)
1. **Seleção de Área em Formulários:** Nos formulários de criar/editar `Evento` e `Tarefa`, o campo `Área` lista **apenas** as áreas ativas (`foi_arquivado = False`) pertencentes ao usuário logado (exceto se o item editado já estiver vinculado a uma área que foi arquivada posteriormente, mantendo-a visível até ser trocada)[cite: 4].
2. **Feedback Imediato:** Toda ação (criar, editar, mudar status, arquivar ou excluir) exibe uma mensagem flash clara no topo da tela (ex: *"Tarefa marcada como concluída!"* ou *"Área excluída e 4 itens desvinculados."*).
3. **Prevenção de Reenvio:** Todas as ações que alteram estado (`status`, `arquivar`, `excluir`) usam requisições `POST` protegidas por `CSRF token` seguidas de redirecionamento (`PRG — Post/Redirect/Get`).