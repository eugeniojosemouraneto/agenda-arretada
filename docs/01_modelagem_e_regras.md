# 01 — Modelagem de Dados e Regras de Negócio (MVP 01)

> **Escopo do MVP 01:** Núcleo funcional contendo o gerenciamento de conta (`Usuario`) e as entidades essenciais de organização (`Area`, `Evento` e `Tarefa`) para validação inicial no banco de dados, Django Admin e interfaces básicas.

---

## 1. Visão Geral e Relacionamentos

* **`Usuario` (1) ── (N) `Area` / `Evento` / `Tarefa`:** Todo registro pertence obrigatoriamente a um único `Usuario` (isolamento total de dados por conta).
* **`Area` (1) ── (N) `Evento`:** Uma Área pode agrupar vários Eventos do mesmo usuário; o vínculo é opcional.
* **`Area` (1) ── (N) `Tarefa`:** Uma Área pode agrupar várias Tarefas do mesmo usuário; o vínculo é opcional.

---

## 2. Entidades (Models)

### 2.1. `Usuario` *(Estende `AbstractUser` do Django)*
Representa o dono da conta e proprietário dos registros da agenda.

| Campo | Tipo / Restrição | Obrigatório | Descrição e Comportamento |
| :--- | :--- | :---: | :--- |
| `id` | AutoField (PK) | Sim | Identificador único. |
| `username` | Texto (único) | Sim | Nome de usuário para login no sistema. |
| `first_name` | Texto | Não | Primeiro nome do usuário. |
| `last_name` | Texto | Não | Sobrenome do usuário. |
| `email` | EmailField (único) | Sim | Endereço de e-mail do usuário. |
| `telefone` | Texto | Não | Número de telefone com DDD (ex: `5562999999999`). Sem validação/verificação por SMS no MVP 01. |
| `date_joined` | DateTime | Automático | Data/hora de cadastro da conta (em UTC). |
| `is_active` | Booleano | Automático | Padrão `True`. Indica se a conta está ativa. |

---

### 2.2. `Area`
Agrupador de contexto de vida, rotina ou projeto pertencente a um usuário (ex.: *Faculdade*, *Trabalho*, *Saúde*).

| Campo | Tipo / Restrição | Obrigatório | Descrição e Comportamento |
| :--- | :--- | :---: | :--- |
| `id` | AutoField (PK) | Sim | Identificador único. |
| `usuario` | ForeignKey (`Usuario`) | Sim | Proprietário da área (`CASCADE` ao excluir o usuário). |
| `nome` | Texto | Sim | Nome curto da área (único **por usuário**, não globalmente). |
| `descricao` | Texto longo | Não | Contexto geral ou objetivo da área. |
| `cor` | Texto (Hex) | Não | Código hexadecimal (ex: `#3B82F6`) para destaque visual. |
| `data_cadastro` | DateTime | Automático | Data/hora de criação (em UTC). |
| `foi_arquivado` | Booleano | Automático | Padrão `False`. Oculta áreas antigas sem apagar histórico. |
| `data_arquivamento` | DateTime | Não | Preenchida ao arquivar; limpa ao desarquivar. |

---

### 2.3. `Evento`
Compromissos com data e/ou horário marcados para acontecer.

| Campo | Tipo / Restrição | Obrigatório | Descrição e Comportamento |
| :--- | :--- | :---: | :--- |
| `id` | AutoField (PK) | Sim | Identificador único. |
| `usuario` | ForeignKey (`Usuario`) | Sim | Proprietário do evento (`CASCADE` ao excluir o usuário). |
| `nome` | Texto | Sim | Título do compromisso. |
| `area` | ForeignKey (`Area`) | Não | Vínculo opcional com uma Área do **mesmo usuário** (`SET_NULL` ao excluir a área). |
| `descricao` | Texto longo | Não | Pauta, anotações ou observações do evento. |
| `status` | Choice (Texto) | Sim | `NAO_OCORREU` (padrão), `PARTICIPEI`, `FALTEI`, `CANCELADO`. |
| `data_cadastro` | DateTime | Automático | Data/hora de criação do registro. |
| `data_inicio` | DateTime | Sim | Data e hora de início do evento. |
| `data_fim` | DateTime | Não | Data e hora de término do evento. |
| `dia_inteiro` | Booleano | Automático | Padrão `False`. Para compromissos sem hora fixa (ex: feriados). |
| `local_ou_link` | Texto | Não | Endereço físico ou URL da reunião. |

---

### 2.4. `Tarefa`
Ações executáveis, com ou sem prazo limite definido.

| Campo | Tipo / Restrição | Obrigatório | Descrição e Comportamento |
| :--- | :--- | :---: | :--- |
| `id` | AutoField (PK) | Sim | Identificador único. |
| `usuario` | ForeignKey (`Usuario`) | Sim | Proprietário da tarefa (`CASCADE` ao excluir o usuário). |
| `nome` | Texto | Sim | Título objetivo da ação. |
| `area` | ForeignKey (`Area`) | Não | Vínculo opcional com uma Área do **mesmo usuário** (`SET_NULL` ao excluir a área). |
| `descricao` | Texto longo | Não | Instruções, detalhes ou links de apoio. |
| `status` | Choice (Texto) | Sim | `PENDENTE` (padrão), `EM_ANDAMENTO`, `CONCLUIDA`, `NAO_CONCLUIDA`. |
| `prioridade` | Choice (Texto) | Não | `BAIXA`, `MEDIA` (padrão), `ALTA`. |
| `data_cadastro` | DateTime | Automático | Data/hora de criação do registro. |
| `data_encerramento` | DateTime | Não | Prazo limite (*deadline*). Vazio = tarefa de *backlog* sem data. |
| `data_conclusao` | DateTime | Não | Preenchida automaticamente quando `status` vira `CONCLUIDA`. |

---

## 3. Regras de Negócio (Camada `services.py`)

### RN01 — Ciclo de Vida e Datas Automáticas
* **Tarefas:**
  * Ao alterar `status` para `CONCLUIDA` $\rightarrow$ preencher `data_conclusao` com a data/hora atual.
  * Ao reabrir uma tarefa concluída (mudando para `PENDENTE`, `EM_ANDAMENTO` ou `NAO_CONCLUIDA`) $\rightarrow$ limpar `data_conclusao` (`None`).
* **Áreas:**
  * Ao marcar `foi_arquivado = True` $\rightarrow$ preencher `data_arquivamento` com a data/hora atual.
  * Ao desarquivar (`foi_arquivado = False`) $\rightarrow$ limpar `data_arquivamento` (`None`).

### RN02 — Semântica dos Status de Tarefa
* **`PENDENTE` / `EM_ANDAMENTO`:** Ações ativas que ainda devem ser executadas.
* **`CONCLUIDA`:** Ação finalizada com sucesso.
* **`NAO_CONCLUIDA`:** Ação encerrada sem execução (ex: prazo expirou ou foi abandonada), mantendo o registro no histórico sem poluir a lista de pendências ativas.

### RN03 — Proteção e Opções ao Excluir ou Arquivar Áreas
* **Exclusão de Área (Dois modos operacionais):**
  1. **Desvincular itens (Padrão / Seguro):** Exclui apenas a `Area` e mantém todos os `Evento`s e `Tarefa`s associados intactos no banco, alterando o campo `area` desses registros para nulo (`None`).
  2. **Exclusão em cascata (Destrutiva):** Exclui a `Area` e remove definitivamente todos os `Evento`s e `Tarefa`s vinculados a ela.
* **Arquivamento:** Áreas com `foi_arquivado = True` não devem aparecer como opção nos formulários de criação de novos eventos ou tarefas.

### RN04 — Consistência Temporal e Fuso Horário
* Em `Evento`, caso `data_fim` seja preenchida, ela deve ser obrigatoriamente maior ou igual a `data_inicio`.
* Todas as datas são gravadas em **UTC** no banco de dados e convertidas para **`America/Sao_Paulo` (Brasília)** na exibição.

### RN05 — Isolamento e Propriedade de Dados (`Usuario`)
* **Escopo de Usuário:** Toda consulta, criação, edição ou exclusão de `Area`, `Evento` e `Tarefa` deve ser filtrada obrigatoriamente pelo `usuario` autenticado/informado.
* **Integridade de Vínculo:** Um `Evento` ou `Tarefa` só pode ser vinculado a uma `Area` que pertença ao **mesmo `Usuario`**.
* **Unicidade por Conta:** Dois usuários diferentes podem ter áreas com o mesmo `nome` (ex: ambos terem uma área *"Trabalho"*), mas um mesmo usuário não pode ter duas áreas com nomes duplicados.
* **Telefone no MVP 01:** O campo `telefone` aceita apenas normalização básica (remoção de espaços/caracteres extras), sem fluxo de verificação ou código de confirmação neste primeiro momento[cite: 2].

---

## 4. Fora de Escopo do MVP 01 (Próximas Iterações)
* Validação/verificação de número de telefone e vínculo automático com ID do Telegram
* `SubTarefa` (checklists dentro de tarefas e conclusão automática bidirecional)
* `Anexo` (upload e vínculo de arquivos físicos)
* `RegistroNotificacao` (lembretes automáticos via Celery + Telegram)[cite: 2]