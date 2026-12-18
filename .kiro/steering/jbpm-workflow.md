---
inclusion: fileMatch
fileMatchPattern: ['**/*Jbpm*.java', '**/*Fluxo*.java', '**/bpm/**/*.java', '**/*.jpdl.xml']
---
# jBPM 3 no PJe - Documentacao Tecnica

## Visao Geral

| Aspecto | Detalhe |
|---|---|
| **Versao** | jBPM 3.2.6.SP1 |
| **Formato** | jPDL 3.2 (XML) |
| **Integracao** | Seam 2 (`<bpm:jbpm/>` em components.xml) |
| **Persistencia** | Hibernate Session separada (ManagedJbpmContext) |
| **Armazenamento** | XML na coluna `tb_fluxo.xml` + tabelas jBPM |

O jBPM e o motor de workflow que controla toda a tramitacao processual no PJe. Cada processo judicial tem uma ou mais instancias de fluxo ativas que determinam em qual tarefa o processo se encontra e quem pode atuar nele.

---

## Estrutura de um Processo jBPM (jPDL 3.2)

```xml
<process-definition xmlns="urn:jbpm.org:jpdl-3.2" name="Fluxo Principal">

    <!-- RAIAS (quem pode executar) -->
    <swimlane name="solicitante">
        <assignment pooled-actors="#{localizacaoAssignment.getPooledActors('1193:1')}"
                    actor-id="#{actor.id}"/>
    </swimlane>

    <!-- INICIO -->
    <start-state name="Inicio">
        <task name="Tarefa inicial" swimlane="solicitante"/>
        <transition to="Analise" name="Analise"/>
    </start-state>

    <!-- NOS DE TAREFA (onde usuarios atuam) -->
    <task-node end-tasks="true" name="Analise">
        <task name="Analise" swimlane="solicitante"/>
        <transition to="Decisao" name="Decidir"/>
        <transition to="Arquivamento" name="Arquivar"/>
    </task-node>

    <!-- TIMERS -->
    <task-node end-tasks="true" name="Aprovacao">
        <task name="Aprovacao" swimlane="solicitante"/>
        <timer name="Notificar" duedate="1 minute" transition="Notificacao"/>
    </task-node>

    <!-- NO DE EMAIL -->
    <mail-node name="Notificacao" to="email@tribunal.jus.br">
        <subject>Assunto</subject>
        <text>Texto do email</text>
        <transition to="Aguardando" name="Aguardando"/>
    </mail-node>

    <!-- SUBPROCESSO -->
    <process-state name="Subfluxo">
        <sub-process name="Fluxo Secundario"/>
        <transition to="Retorno" name="Retorno"/>
    </process-state>

    <!-- FIM -->
    <end-state name="Termino"/>

    <!-- EVENTOS (todos delegam para JbpmEvents.raiseEvent) -->
    <event type="node-enter">
        <script>br.jus.pje.nucleo.util.JbpmEvents.raiseEvent(executionContext)</script>
    </event>
    <!-- ... 15 tipos de evento ... -->
</process-definition>
```

---

## Ciclo de Vida do Workflow

```
[1] AUTUACAO DO PROCESSO
    |-- ProcessoHome.persist() cria Processo
    |-- FluxoManager.iniciarFluxo(processo, fluxo)
    |       |-- JbpmContext.deployProcessDefinition() (se necessario)
    |       |-- ProcessInstance criada (jbpm_processinstance)
    |       |-- Token posicionado no start-state
    |       |-- TaskInstance criada para tarefa inicial
    |       |-- ProcessoInstance criada (tb_processo_instance)
    |       |-- Variavel "processo" = idProcesso
    |
    v
[2] TAREFA ATIVA (usuario ve no painel)
    |-- ActorTaskList busca tarefas por actorId/pooledActors
    |-- Painel exibe processos agrupados por tarefa
    |-- Usuario seleciona processo
    |
    v
[3] INICIO DA TAREFA
    |-- FluxoService.iniciarProcesso(processo, idTaskInstance)
    |       |-- BusinessProcess.setTaskId(idTaskInstance)
    |       |-- JbpmUtil.restaurarVariaveis(taskInstance)
    |       |-- BusinessProcess.startTask() (marca inicio)
    |       |-- taskInstance.setActorId(login)
    |
    v
[4] EXECUCAO DA TAREFA (usuario trabalha)
    |-- TaskInstanceHome.createInstance()
    |       |-- Carrega variaveis da tarefa (VariableAccess)
    |       |-- Identifica tipo: editor, form, frame, etc.
    |       |-- Renderiza tela adequada
    |-- Usuario edita documento, assina, etc.
    |
    v
[5] MOVIMENTACAO (avanco do fluxo)
    |-- TaskInstanceHome.end(transicao) ou FluxoService.finalizarTarefa()
    |       |-- Valida variaveis obrigatorias
    |       |-- Lanca movimentacao (evento CNJ)
    |       |-- taskInstance.end(transicao)
    |       |-- jBPM avanca token para proximo no
    |       |-- Nova TaskInstance criada no proximo task-node
    |       |-- Eventos disparados (task-end, node-leave, node-enter, task-create)
    |       |-- JbpmEventsHandler.refreshPainel() limpa actorId
    |
    v
[6] ENCERRAMENTO DO FLUXO
    |-- Token chega ao end-state
    |-- ProcessInstance.end() chamado
    |-- JbpmEventsHandler.inativarFluxo() -> ProcessoInstance.ativo = false
    |-- Processo pode ter outros fluxos ativos (subprocessos)
```

---

## Atribuicao de Tarefas (Swimlanes)

### Mecanismo: LocalizacaoAssignment

```java
// Expressao no XML do fluxo:
// pooled-actors="#{localizacaoAssignment.getPooledActors('1193:1')}"
// Formato: 'idLocalizacao:idPapel'

@Name("localizacaoAssignment")
public class LocalizacaoAssignment {
    public Set<String> getPooledActors(String... localPapel) {
        // Mapeia Localizacao + Papel do PJe para pooledActors do jBPM
        // Resultado: conjunto de actorIds que podem executar a tarefa
    }
}
```

### Quem Ve a Tarefa no Painel

```
Tarefa visivel para usuario SE:
1. usuario.login == taskInstance.actorId (tarefa atribuida)
   OU
2. usuario pertence ao pooledActors da swimlane
   (tem UsuarioLocalizacao com localizacao + papel da raia)
```

### Tabela Bridge: tb_proc_localizacao_ibpm

```sql
-- Mapeia tarefas jBPM para localizacoes PJe
CREATE TABLE tb_proc_localizacao_ibpm (
    id_processo_localizacao SERIAL,
    id_task_jbpm BIGINT,        -- FK para jbpm_task
    id_localizacao INTEGER,     -- FK para tb_localizacao
    id_papel INTEGER            -- FK para tb_papel
);
```

---

## Variaveis de Fluxo

### Variaveis Padrao

| Variavel | Tipo | Descricao |
|---|---|---|
| `processo` | Integer | ID do ProcessoTrf |
| `minutaEmElaboracao` | Long | ID do documento em edicao |
| `atoProferido` | Long | ID do documento assinado (decisao) |
| `ultimoDocumentoJuntadoNesteFluxo` | Long | Ultimo documento juntado |
| `pje:fluxo:transicao:dispensaRequeridos` | String | Transicao que dispensa validacao |
| `pje:fluxo:fecharTelaAoMovimentar` | Boolean | Fecha tela apos movimentar |

### Tipos de Variavel de Tarefa (VariableAccess)

```
Formato: "tipo:nome"

Tipos:
- textEditCombo          -> Editor de texto com combo de tipo
- textEditSignature      -> Editor com assinatura
- textEditAndAttachmentSignature -> Editor + anexo + assinatura
- editorLibreOffice      -> Editor LibreOffice Online
- frame                  -> iFrame (Angular ou externo)
- form                   -> Formulario (Home)
- movimentarLote         -> Atividade em lote: movimentar
- minutarLote            -> Atividade em lote: minutar
- assinarLote            -> Atividade em lote: assinar
- intimarLote            -> Atividade em lote: intimar
- designarAudienciaLote  -> Atividade em lote: audiencia
- designarPericiaLote    -> Atividade em lote: pericia
- ngModule               -> Modulo Angular
```

---

## Deploy de Fluxo

### Fluxo de Publicacao

```
[1] Admin edita fluxo na tela (ProcessBuilder)
    |-- Adiciona/remove nos, transicoes, raias
    |-- Configura variaveis, eventos, timers
    |
    v
[2] ProcessBuilder.validaXMLFluxo()
    |-- Gera XML (JpdlXmlWriter.toString)
    |-- Valida consistencia
    |-- Cadastra nos de desvio (se habilitado)
    |
    v
[3] ProcessBuilder.deployFluxo()
    |-- updateFluxo() -> atualiza jbpm_node e jbpm_task renomeados
    |-- Salva XML em tb_fluxo
    |-- JbpmUtil.getGraphSession().deployProcessDefinition()
    |-- Flush da sessao jBPM
    |
    v
[4] JbpmEventsHandler.updatePostDeploy() (Observer)
    |-- atualizarProcessos() -> migra instancias ativas para nova versao
    |       |-- UPDATE jbpm_processinstance SET processdefinition_ = novo
    |       |-- UPDATE jbpm_token SET node_ = novo (por nome)
    |       |-- UPDATE jbpm_taskinstance SET task_ = novo (por nome)
    |-- atualizarProcessoLocalizacaoIbpm() -> recria mapeamento
    |-- inserirTarefas() -> popula tb_tarefa
    |-- inserirVersoesTarefas() -> popula tb_tarefa_jbpm
```

### Migracao de Instancias (Hot Deploy)

```sql
-- Migra TODAS as instancias ativas para a nova versao do fluxo
UPDATE jbpm_processinstance pi
SET processdefinition_ = :novoId
FROM jbpm_processdefinition pd
WHERE pd.id_ = pi.processdefinition_
  AND pd.name_ = :nomeFluxo
  AND pi.end_ IS NULL;

-- Migra tokens para novos nos (por nome)
UPDATE jbpm_token t
SET node_ = (SELECT n.id_ FROM jbpm_node n WHERE n.name_ = nomeAntigo AND n.processdefinition_ = :novoId)
WHERE t.end_ IS NULL;

-- Migra task instances para novas tasks (por nome)
UPDATE jbpm_taskinstance ti
SET task_ = (SELECT t.id_ FROM jbpm_task t WHERE t.name_ = nomeAntigo AND t.processdefinition_ = :novoId)
WHERE ti.end_ IS NULL;
```

**RISCO:** Se um no for renomeado no novo fluxo, a migracao falha silenciosamente.

---

## Subprocessos

### Mecanismo

```java
// SubprocessActionHandler.java

@Observer(EVENTTYPE_SUBPROCESS_CREATED)
public void copyVariablesToSubprocess(ExecutionContext ctx) {
    // Copia TODAS as variaveis do processo pai para o subprocesso
    // Cria ProcessoInstance para o subprocesso
}

@Observer(EVENTTYPE_SUBPROCESS_END)
public void copyVariablesFromSubprocess(ExecutionContext ctx) {
    // Copia variaveis de volta para o processo pai
    // Inativa ProcessoInstance do subprocesso
    // Atualiza localizacao/cargo do processo pai
}
```

### Fluxo de Subprocesso

```
Processo Principal (PI=100)
    |-- Tarefa "Analise" -> transicao "Subfluxo"
    |       |
    |       v
    |   Subprocesso (PI=200)
    |       |-- Variaveis copiadas do pai
    |       |-- ProcessoInstance(200) criada
    |       |-- Executa tarefas do subfluxo
    |       |-- Ao terminar: variaveis copiadas de volta
    |       |-- ProcessoInstance(200).ativo = false
    |       |
    |       v
    |-- Retorna ao processo principal
    |-- Proxima tarefa apos o process-state
```

---

## Tabelas jBPM

| Tabela | Conteudo | Volume |
|---|---|---|
| `jbpm_processdefinition` | Definicoes de fluxo (versoes) | Dezenas |
| `jbpm_processinstance` | Instancias de fluxo (1 por processo) | Centenas de milhares |
| `jbpm_taskinstance` | Instancias de tarefa (historico) | Milhoes |
| `jbpm_token` | Ponteiros de execucao | Centenas de milhares |
| `jbpm_node` | Nos das definicoes | Milhares |
| `jbpm_task` | Tarefas das definicoes | Milhares |
| `jbpm_swimlane` | Raias das definicoes | Centenas |
| `jbpm_variableinstance` | Variaveis de processo | Milhoes |
| `jbpm_byteblock` | Valores serializados | Milhoes |

### Tabelas PJe (Bridge)

| Tabela | Conteudo |
|---|---|
| `tb_fluxo` | Definicao do fluxo (XML, nome, codigo, datas) |
| `tb_processo_instance` | Link processo <-> instancia jBPM |
| `tb_proc_localizacao_ibpm` | Mapeamento tarefa <-> localizacao + papel |
| `tb_tarefa` | Dicionario de tarefas (nome unico por fluxo) |
| `tb_tarefa_jbpm` | Versoes de cada tarefa (ids jBPM) |

---

## Integracao com Hibernate

### Duas Sessoes Separadas

```
[EntityManager PJe] (Seam managed-persistence-context)
    |-- Entidades PJe (Processo, Pessoa, Documento, etc.)
    |-- Escopo: CONVERSATION
    |-- Flush: MANUAL

[Session jBPM] (ManagedJbpmContext)
    |-- Entidades jBPM (ProcessInstance, TaskInstance, Token, etc.)
    |-- Gerenciada pelo Seam (<bpm:jbpm/>)
    |-- Flush: automatico (jBPM controla)
```

### Problema: Sincronizacao entre Sessoes

```
Cenario: Movimentar processo

1. EntityManager PJe: carrega ProcessoTrf
2. Session jBPM: carrega TaskInstance
3. FluxoService.finalizarTarefa():
   - Usa EntityManager para lancar movimentacao
   - Usa Session jBPM para ti.end(transicao)
   - Ambas precisam commitar na mesma transacao JTA
4. Se erro no jBPM: rollback afeta ambas sessoes
5. Se erro no PJe: jBPM pode ja ter avancado o token
```

### JbpmUtil.restaurarVariaveis()

```java
// Problema: variaveis jBPM podem ter LazyInitializationException
// ao serem acessadas fora do contexto original

// Solucao: cache de variaveis sanitizadas (JVM-level)
private static final ConcurrentMap<Long, ConcurrentMap<String, Boolean>> sanitizedCache;

// Ao restaurar variaveis de uma tarefa:
// 1. Verifica se ja foi sanitizada (cache)
// 2. Se nao, deserializa do jbpm_byteblock
// 3. Converte para String (evita LazyInitializationException)
// 4. Marca como sanitizada no cache
```

---

## Gargalos e Riscos

### Criticos

| # | Risco | Impacto |
|---|---|---|
| 1 | **Hot deploy migra TODAS as instancias** | Se fluxo tem 100k processos, UPDATE massivo bloqueia banco |
| 2 | **jbpm_variableinstance cresce sem limite** | Cada tarefa acumula variaveis, nunca limpas |
| 3 | **Subprocesso copia TODAS as variaveis** | Duplicacao massiva de dados em jbpm_variableinstance |
| 4 | **Sessao jBPM separada do EntityManager** | Inconsistencia possivel se uma commita e outra falha |
| 5 | **Token lock (desbloqueiaTokenLock)** | Concorrencia em tarefas pode causar deadlock |

### Altos

| # | Risco | Impacto |
|---|---|---|
| 6 | **Migracao por nome de no** | Se no renomeado, instancias ficam em "limbo" |
| 7 | **jbpm_byteblock com objetos serializados** | Desserializacao pode falhar apos mudanca de classe |
| 8 | **Flush automatico do jBPM** | Pode conflitar com flush MANUAL do EntityManager PJe |
| 9 | **Sem versionamento de variaveis** | Variavel alterada em subprocesso sobrescreve a do pai |
| 10 | **ActorTaskList sem paginacao** | Carrega TODAS as tarefas do usuario de uma vez |

### Concorrencia

```
Cenario: 2 usuarios tentam movimentar o mesmo processo

Usuario A: BusinessProcess.resumeTask(123)
    -> Token locked pelo jBPM
Usuario B: BusinessProcess.resumeTask(123)
    -> Token ja locked -> ERRO ou espera

Mitigacao: desbloqueiaTokenLock() no TaskInstanceHome
    -> Desbloqueia token antes de iniciar tarefa
    -> RISCO: pode permitir movimentacao simultanea!
```

---

## Eventos jBPM Observados no PJe

| Evento | Observer | Acao |
|---|---|---|
| `process-start` | SubprocessActionHandler | Seta variavel "processo" |
| `process-end` | JbpmEventsHandler | Inativa ProcessoInstance |
| `task-end` | JbpmEventsHandler | Limpa actorId, remove caixa |
| `subprocess-created` | SubprocessActionHandler | Copia variaveis, cria ProcessoInstance |
| `subprocess-end` | SubprocessActionHandler | Copia variaveis de volta, inativa |
| `postDeployEvent` | JbpmEventsHandler | Atualiza instancias, tarefas, localizacoes |
| Todos os 16 tipos | JbpmEvents.raiseEvent() | Delega para Seam Events |

---

## Resumo da Arquitetura

```
+------------------------------------------------------------------+
|                    TELA (Painel do Usuario)                        |
|  Lista tarefas por actorId/pooledActors                          |
+-------------------------------+----------------------------------+
                                |
                                v
+-------------------------------+----------------------------------+
|                    TaskInstanceHome                                |
|  Carrega variaveis, renderiza editor/form, valida, movimenta     |
+-------------------------------+----------------------------------+
                                |
                +---------------+---------------+
                |                               |
                v                               v
+---------------+----------+    +---------------+------------------+
| FluxoService             |    | JbpmEventsHandler                |
| iniciarProcesso()        |    | @Observer(TASK_END, PROCESS_END) |
| finalizarTarefa()        |    | refreshPainel()                  |
| movimentar()             |    | inativarFluxo()                  |
+--------------------------+    +----------------------------------+
                |                               |
                v                               v
+---------------+-------------------------------+------------------+
|                    ManagedJbpmContext (Session jBPM)               |
|  ProcessInstance, TaskInstance, Token, VariableInstance            |
+-------------------------------+----------------------------------+
                                |
                                v
+-------------------------------+----------------------------------+
|                    PostgreSQL (schema public)                      |
|  jbpm_processinstance, jbpm_taskinstance, jbpm_variableinstance   |
|  jbpm_token, jbpm_node, jbpm_task, jbpm_swimlane                 |
+------------------------------------------------------------------+
```
