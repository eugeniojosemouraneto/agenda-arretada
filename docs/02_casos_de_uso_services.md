# 02 — Casos de Uso (`services.py`) — MVP 01

> **Princípio de Arquitetura:** Nenhuma view (Web), comando (Bot) ou ação do Admin deve alterar o banco de dados pulando regras de negócio. Toda operação de escrita ou consulta complexa passa pelas funções abaixo e exige o contexto do `usuario` (RN05).

---

## 1. Casos de Uso — `Usuario`

### `criar_usuario`
* **Entradas:** `username`, `email`, `password` (obrigatórios); `first_name`, `last_name`, `telefone` (opcionais).
* **Regras e Validações:**
  * Validar unicidade de `username` e `email`.
  * Armazenar a senha criptografada (`set_password` do Django).
  * Limpar espaços/pontuação desnecessária do `telefone` se informado (sem exigir validação externa no MVP 01).
* **Retorno:** Instância do `Usuario` criado.

### `editar_perfil_usuario`
* **Entradas:** `usuario_id`, campos editáveis (`first_name`, `last_name`, `email`, `telefone`).
* **Regras e Validações:**
  * Se `email` for alterado, validar se já não está em uso por outro `Usuario`.
  * Normalizar o `telefone` (permitindo limpar o campo enviando vazio/`None`).
* **Retorno:** Instância do `Usuario` atualizado.

### `alterar_senha_usuario`
* **Entradas:** `usuario_id`, `senha_atual`, `nova_senha`.
* **Regras e Validações:**
  * Conferir se `senha_atual` corresponde à senha gravada antes de aplicar `set_password(nova_senha)`.
* **Retorno:** Confirmação de alteração.

---

## 2. Casos de Uso — `Area`

### `criar_area`
* **Entradas:** `usuario`, `nome` (obrigatórios); `descricao`, `cor` (opcionais).
* **Regras e Validações:**
  * Remover espaços extras nas pontas do `nome`.
  * **RN05:** Validar se já existe outra `Area` com o mesmo `nome` **para aquele `usuario`** (ignorar maiúsculas/minúsculas).
  * Iniciar com `foi_arquivado = False` e `data_arquivamento = None`.
* **Retorno:** Instância da `Area` criada.

### `editar_area`
* **Entradas:** `usuario`, `area_id`, campos atualizados (`nome`, `descricao`, `cor`).
* **Regras e Validações:**
  * Garantir que a `Area` pertence ao `usuario` (RN05).
  * Se `nome` for alterado, validar unicidade contra as demais áreas do mesmo `usuario`.
* **Retorno:** Instância da `Area` atualizada.

### `arquivar_area`
* **Entradas:** `usuario`, `area_id`.
* **Regras e Validações (RN01 e RN05):**
  * Garantir que a `Area` pertence ao `usuario`.
  * Se já estiver arquivada, não sobrescrever a `data_arquivamento` original (operação idempotente).
  * Caso ativa: definir `foi_arquivado = True` e `data_arquivamento = agora (UTC)`.
* **Retorno:** Instância da `Area` arquivada.

### `desarquivar_area`
* **Entradas:** `usuario`, `area_id`.
* **Regras e Validações (RN01 e RN05):**
  * Garantir que a `Area` pertence ao `usuario`.
  * Definir `foi_arquivado = False` e `data_arquivamento = None`.
* **Retorno:** Instância da `Area` reativada.

### `excluir_area`
* **Entradas:** `usuario`, `area_id`, `excluir_itens_vinculados` (Booleano, padrão `False`).
* **Regras e Validações (RN03 e RN05):**
  * Garantir que a `Area` pertence ao `usuario`.
  * Executar a operação dentro de uma transação atômica (`transaction.atomic`).
  * **Se `excluir_itens_vinculados = False` (Opção 1 — Padrão):** Excluir apenas o registro da `Area`, garantindo que todos os `Evento`s e `Tarefa`s vinculados tenham seu campo atualizado para `area = None`.
  * **Se `excluir_itens_vinculados = True` (Opção 2):** Excluir primeiro todos os `Evento`s e `Tarefa`s vinculados àquela `Area` e, em seguida, excluir o registro da `Area`.
* **Retorno:** Confirmação de exclusão (com contagem de itens desvinculados ou excluídos).

### `listar_areas`
* **Entradas:** `usuario`, `filtro_arquivadas` (opções: `ATIVAS` [padrão], `ARQUIVADAS`, `TODAS`).
* **Comportamento:** Retorna apenas as áreas do `usuario`, ordenadas alfabeticamente por `nome`.

---

## 3. Casos de Uso — `Evento`

### `criar_evento`
* **Entradas:** `usuario`, `nome`, `data_inicio` (obrigatórios); `data_fim`, `dia_inteiro` (padrão `False`), `area_id`, `descricao`, `local_ou_link` (opcionais).
* **Regras e Validações:**
  * **RN04:** Se `data_fim` for informada, validar que `data_fim >= data_inicio`.
  * **RN03 e RN05:** Se `area_id` for informada, validar que a `Area` pertence ao `usuario` e **não** está arquivada (`foi_arquivado = False`).
  * Vincular ao `usuario` e iniciar com `status = NAO_OCORREU`.
* **Retorno:** Instância do `Evento` criado.

### `editar_evento`
* **Entradas:** `usuario`, `evento_id`, campos editáveis (`nome`, `data_inicio`, `data_fim`, `dia_inteiro`, `area_id`, `descricao`, `local_ou_link`).
* **Regras e Validações:**
  * Garantir que o `Evento` pertence ao `usuario` (RN05).
  * Revalidar **RN04** (`data_fim >= data_inicio`) considerando os novos valores.
  * Se `area_id` for alterada para uma nova área, validar **RN03 e RN05** (pertence ao mesmo `usuario` e está ativa).
* **Retorno:** Instância do `Evento` atualizado.

### `alterar_status_evento`
* **Entradas:** `usuario`, `evento_id`, `novo_status`.
* **Regras e Validações:**
  * Garantir que o `Evento` pertence ao `usuario` (RN05).
  * Validar se `novo_status` pertence aos valores permitidos (`NAO_OCORREU`, `PARTICIPEI`, `FALTEI`, `CANCELADO`).
* **Retorno:** Instância do `Evento` atualizado.

### `excluir_evento`
* **Entradas:** `usuario`, `evento_id`.
* **Regras e Validações:** Garantir que o `Evento` pertence ao `usuario` antes de excluir (RN05).
* **Retorno:** Confirmação de exclusão.

### `listar_eventos`
* **Entradas:** `usuario` (obrigatório); filtros opcionais (`data_inicial`, `data_final`, `area_id`, `status`, `incluir_em_andamento_no_periodo` [padrão `True`]).
* **Regra de Sobreposição de Período (Multi-dias e Multi-semanas):**
  * Quando `data_inicial` e/ou `data_final` forem informadas, o filtro deve buscar qualquer evento cuja janela de duração se cruze com o período consultado:
    * **Eventos com `data_fim` informada:** `data_inicio <= data_final` **E** `data_fim >= data_inicial` (captura eventos que começaram antes do período e ainda estão acontecendo, eventos que terminam depois do período e eventos que atravessam toda a janela).
    * **Eventos sem `data_fim`:** `data_inicial <= data_inicio <= data_final`.
* **Comportamento:** Retorna apenas eventos do `usuario`, ordenados cronologicamente por `data_inicio` crescente.

---

## 4. Casos de Uso — `Tarefa`

### `criar_tarefa`
* **Entradas:** `usuario`, `nome` (obrigatórios); `area_id`, `descricao`, `prioridade` (padrão `MEDIA`), `data_encerramento` (opcionais).
* **Regras e Validações:**
  * **RN03 e RN05:** Se `area_id` for informada, validar que a `Area` pertence ao `usuario` e está ativa (`foi_arquivado = False`).
  * Vincular ao `usuario` e iniciar com `status = PENDENTE` e `data_conclusao = None`.
* **Retorno:** Instância da `Tarefa` criada.

### `editar_tarefa`
* **Entradas:** `usuario`, `tarefa_id`, campos editáveis (`nome`, `area_id`, `descricao`, `prioridade`, `data_encerramento`).
* **Regras e Validações:**
  * Garantir que a `Tarefa` pertence ao `usuario` (RN05).
  * Se `area_id` for alterada para uma nova área, validar **RN03 e RN05** (pertence ao mesmo `usuario` e está ativa).
* **Retorno:** Instância da `Tarefa` atualizada.

### `alterar_status_tarefa`
* **Entradas:** `usuario`, `tarefa_id`, `novo_status`.
* **Regras e Validações (RN01, RN02 e RN05):**
  * Garantir que a `Tarefa` pertence ao `usuario`.
  * Validar se `novo_status` pertence a: `PENDENTE`, `EM_ANDAMENTO`, `CONCLUIDA`, `NAO_CONCLUIDA`.
  * Se `novo_status == CONCLUIDA`: gravar `data_conclusao = agora (UTC)` (se já não estiver concluída).
  * Se `novo_status != CONCLUIDA`: definir `data_conclusao = None`.
* **Retorno:** Instância da `Tarefa` atualizada.

### `excluir_tarefa`
* **Entradas:** `usuario`, `tarefa_id`.
* **Regras e Validações:** Garantir que a `Tarefa` pertence ao `usuario` antes de excluir (RN05).
* **Retorno:** Confirmação de exclusão.

### `listar_tarefas`
* **Entradas:** `usuario` (obrigatório); filtros opcionais (`area_id`, `status`, `apenas_ativas`, `prioridade`, `apenas_atrasadas`, `apenas_sem_prazo`).
* **Comportamento:** Filtra apenas tarefas do `usuario`, ordenando por prazo mais próximo (`data_encerramento` crescente, deixando tarefas sem prazo por último) e, como desempate, por prioridade (`ALTA` > `MEDIA` > `BAIXA`).

---

## 5. Consultas Combinadas — Painéis ("Hoje" e "Semanal")

### `obter_resumo_do_dia`
* **Entradas:** `usuario` (obrigatório), `data_referencia` (padrão: data atual no fuso `America/Sao_Paulo`).
* **Definição da Janela Temporal:** Converter `data_referencia` (de `00:00:00` até `23:59:59` no horário de Brasília) para o intervalo correspondente em **UTC** (`inicio_dia_utc` e `fim_dia_utc`).
* **Comportamento:** Agrega em uma única chamada os três blocos principais do dia **exclusivos do `usuario`**:
  1. **Eventos ativos no dia (incluindo eventos de múltiplos dias/semanas):**
     * **Eventos com `data_fim` informada:** retornar todos do `usuario` cuja janela se sobrepõe ao dia analisado (`data_inicio <= fim_dia_utc` **E** `data_fim >= inicio_dia_utc`).
     * **Eventos sem `data_fim`:** retornar aqueles do `usuario` que iniciam dentro do dia (`inicio_dia_utc <= data_inicio <= fim_dia_utc`).
     * *(Opcional na apresentação)* Calcular o indicador de progresso para eventos que cruzam mais de um dia (ex: *"Dia 2 de 10"*).
     * Ordenar cronologicamente por `data_inicio` crescente.
  2. **Tarefas para hoje:** `Tarefa`s ativas (`PENDENTE` / `EM_ANDAMENTO`) do `usuario` com `data_encerramento` dentro do intervalo `[inicio_dia_utc, fim_dia_utc]`.
  3. **Tarefas atrasadas:** `Tarefa`s ativas (`PENDENTE` / `EM_ANDAMENTO`) do `usuario` com `data_encerramento < inicio_dia_utc`.
* **Retorno:** Dicionário estruturado com as três listas (reutilizável tanto na tela inicial Web quanto no futuro comando `/hoje` do Bot).

### `obter_resumo_semanal`
* **Entradas:** `usuario` (obrigatório), `data_referencia` (padrão: data atual no fuso `America/Sao_Paulo`), `modo_semana` (opções: `CALENDARIO` [Segunda a Domingo da semana da `data_referencia`] ou `PROXIMOS_7_DIAS` [padrão para visão corrida]).
* **Definição da Janela Temporal:** Calcular `inicio_semana_utc` (`00:00:00` do primeiro dia da janela em Brasília) e `fim_semana_utc` (`23:59:59` do último dia da janela em Brasília).
* **Comportamento:** Agrega os dados semanais **exclusivos do `usuario`**:
  1. **Eventos ativos na semana (incluindo eventos que duram mais de uma semana):**
     * **Eventos com `data_fim` informada:** retornar todos do `usuario` cuja janela se sobrepõe à semana analisada (`data_inicio <= fim_semana_utc` **E** `data_fim >= inicio_semana_utc`). Assim, um evento iniciado na semana anterior e que termina nesta semana (ou atravessa a semana inteira) aparece normalmente.
     * **Eventos sem `data_fim`:** retornar aqueles do `usuario` que ocorrem dentro do intervalo (`inicio_semana_utc <= data_inicio <= fim_semana_utc`).
     * Ordenar cronologicamente por `data_inicio` crescente.
  2. **Tarefas da semana:** `Tarefa`s ativas (`PENDENTE` / `EM_ANDAMENTO`) do `usuario` com `data_encerramento` dentro do intervalo `[inicio_semana_utc, fim_semana_utc]`.
  3. **Tarefas atrasadas:** `Tarefa`s ativas (`PENDENTE` / `EM_ANDAMENTO`) do `usuario` com `data_encerramento < inicio_semana_utc`.
* **Retorno:** Dicionário estruturado com os eventos e tarefas da semana (podendo também agrupar dia a dia dentro da semana para facilitar a renderização da grade semanal no site e o futuro comando `/semana` do Bot)[cite: 3].