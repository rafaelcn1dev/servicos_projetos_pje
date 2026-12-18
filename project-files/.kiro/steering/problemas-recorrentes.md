---
inclusion: auto
name: pje-problemas-recorrentes
description: LazyInitialization, limbo jBPM, memoria, concorrencia, N+1 e riscos historicos
---
# Problemas Recorrentes e Riscos Historicos - PJe

## 1. LazyInitializationException (RECORRENTE)

### Evidencias no Codigo

| Local | Issue | Solucao Aplicada |
|---|---|---|
| `JbpmUtil.restaurarVariaveis()` | Variaveis jBPM com entidades detached | Recarrega entidade via find() |
| `DistribuicaoService` (PJEVII-4876) | ProcessoTrf detached apos redistribuicao | `recarregaParaEvitarLazyInitializationException()` |
| `ProcessoTrfRedistribuicaoHome` | Mesmo problema na redistribuicao | Metodo identico de reload |
| `SessaoJTFechamentoPautaProcessor` (PJEII-6416) | Sessao detached no fechamento de pauta | Reload via `sessaoManager.find()` |
| `TaskAction` | Transicoes do jBPM com lazy | Try-catch com fallback para TaskInstance.instance() |
| `ComunicacaoProcessualAction` | Municipio.estado lazy | Try-catch com reload por ID |
| `BaixarArquivoContatosTelegramaAction` | Mesmo problema de municipio | Mesmo padrao try-catch |
| `DiligenciaHome` | ProcessoExpediente lazy | Reload via manager.findById() |
| `GeradorPdfUnificado` | ProcessoTrf.partes lazy | Try-catch com `processoParteManager.recuperaPartes()` |
| `ComunicacaoProcessualDTO` | ProcessoExpediente lazy em DTO | Reload via ProcessoTrfManager |
| `PreparaAtoComunicacaoAction` (Mantis 180985) | Expediente serializado no jBPM com ids gerados numa assinatura que fez rollback (`dao.sgbd.error.detachedObject`) | Contorno: remover e incluir o destinatario. Ver `mantis-0180985-preparar-comunicacao-detached-object.md` |

### Causa Raiz

```
1. EntityManager com escopo CONVERSATION (10 min)
2. Objetos carregados em uma conversacao sao usados em outra
3. jBPM serializa entidades em variaveis (jbpm_byteblock)
4. Ao desserializar, entidade esta DETACHED do EntityManager
5. Acesso a propriedade LAZY em objeto detached = LazyInitializationException
```

### Padrao de "Solucao" (Anti-pattern)

```java
// Padrao recorrente: recarregar entidade para evitar lazy
private ProcessoTrf recarregaParaEvitarLazyInitializationException(Integer id) {
    return processoTrfDAO.find(ProcessoTrf.class, id);
}

// Outro padrao: try-catch silencioso
try {
    estado = municipio.getEstado();
} catch (LazyInitializationException e) {
    estado = entityManager.find(Estado.class, municipio.getEstado().getIdEstado());
}
```

---

## 2. Processos em "Limbo" (jBPM)

### Evidencia

```java
// ProcessoJbpmLimboAction.java - Tela dedicada para corrigir processos em limbo!
@Name("processoJbpmLimboAction")
public class ProcessoJbpmLimboAction {
    public void pesquisarLimbo() {
        processoList = processoJbpmLimboManager.consultaProcessoNoLimbo();
    }
    public void corrigeProcesso() {
        processoJbpmLimboManager.corrigeProcesso(this.processoParaCorrecao, ...);
    }
}

// ConsultaProcessoFluxoAbertoTarefaFechadaIbpm - entidade para consultar limbo
```

### Causa

```
Processo em "limbo" = instancia jBPM ativa mas sem tarefa aberta
Causas:
1. Deploy de fluxo renomeou no -> token aponta para no inexistente
2. Excecao durante movimentacao -> tarefa fechou mas token nao avancou
3. Subprocesso encerrou mas processo pai nao retomou
4. Concorrencia: 2 usuarios movimentaram simultaneamente
```

### Impacto

- Processo fica invisivel no painel do usuario
- Nao pode ser movimentado
- Requer intervencao manual (tela administrativa)
- Pode afetar prazos processuais

---

## 3. Memory Leaks (EntityManager + Conversacao)

### Evidencias

```java
// EntityUtil.getEntityManager().clear() - usado em emergencia
// PainelSessaoJulgamentoAction.java:
public void refreshAgenda() {
    Contexts.removeFromAllContexts("agendaSessao");
    EntityUtil.getEntityManager().clear(); // LIMPA TUDO do EntityManager!
}

// MagistradoSessaoJulgamentoAction.java:
public void atualizarProcessoApregoado() {
    EntityUtil.getEntityManager().clear(); // Mesmo padrao de emergencia
    super.carregarListaPautaSessaoGrid();
}

// HabilitacaoAutosManager.java:
public void clear() {
    habilitacaoAutosDAO.clear(); // Delega para DAO que faz em.clear()
}
```

### Causa

```
1. EntityManager CONVERSATION acumula objetos por 10 minutos
2. Sessao de julgamento carrega centenas de processos + partes + votos
3. Sem clear() automatico, memoria cresce ate OOM
4. Solucao de emergencia: em.clear() (perde TODOS os objetos managed)
5. Efeito colateral: objetos em uso ficam detached -> LazyInitializationException
```

### Ciclo Vicioso

```
Memoria cresce -> em.clear() -> objetos detached -> LazyInitializationException
    -> reload de entidades -> mais objetos no EntityManager -> memoria cresce
```

---

## 4. Concorrencia e Locks

### PrevencaoService (synchronized)

```java
// PrevencaoService.java - lock global para prevencao!
private static final Object lock = new Object();

@Transactional
public void iniciarFluxoPrevencao(ProcessoTrfConexao conexao) {
    synchronized (lock) { // LOCK GLOBAL - serializa TODAS as prevencoes
        boolean existe = fluxoManager.existeFluxoComVariavel(...);
        if (!existe) {
            // inicia fluxo
        }
    }
}

// PrevencaoServiceSynchronized.java - metodo static synchronized!
public static synchronized void iniciarFluxoPrevencao(...) {
    UserTransaction transaction = Transaction.instance();
    transaction.begin();
    // ... operacao ...
    transaction.commit();
}
```

### Impacto

- `synchronized` em metodo static = lock na CLASSE (JVM-wide)
- Todas as prevencoes sao serializadas (1 por vez)
- Se prevencao demora (query pesada), fila cresce
- Em cluster: synchronized nao funciona entre JVMs!

### RedistribuicaoLoteObserver (synchronized no contexto)

```java
// RedistribuicaoLoteObserver.java
synchronized (applicationContext) {
    long numero = (Long) applicationContext.get("pje:redistribuicao:lote:numeroProcessos");
    // ... atualiza contador ...
}
```

---

## 5. ViewExpiredException

### Configuracao

```xml
<!-- web.xml -->
<context-param>
    <param-name>com.sun.faces.numberOfViewsInSession</param-name>
    <param-value>4</param-value> <!-- APENAS 4 views! -->
</context-param>

<!-- pages.xml - tratamento -->
<exception class="javax.faces.application.ViewExpiredException">
    <redirect view-id="#{not identity.loggedIn? '/login.xhtml': '/error.xhtml'}">
        <message>Sua pagina expirou, por favor tente novamente.</message>
    </redirect>
</exception>
```

### Causa

```
1. Usuario abre 5+ abas -> 5a aba invalida a 1a (max 4 views)
2. Conversacao expira (10 min inatividade) -> ViewState invalido
3. Back button do browser -> view anterior ja descartada
4. AJAX timeout -> view nao atualizada no servidor
```

### Frequencia Estimada: ALTA (usuarios reclamam constantemente)

---

## 6. N+1 Queries

### Pontos Conhecidos

| Local | Entidade | Problema |
|---|---|---|
| Listagem de processos | ProcessoTrf -> ProcessoParte | EAGER em ProcessoParte (Pessoa, TipoParte, ProcessoTrf) |
| Painel do usuario | ProcessoTrf -> partes -> nomes | Cada processo carrega partes para exibir nome |
| Autos digitais | ProcessoDocumento -> tipo -> bin | Cada documento carrega tipo e binario |
| Sessao julgamento | Sessao -> pauta -> processos -> partes | 12+ JOIN FETCH necessarios |
| Arvores hierarquicas | AssuntoTrf, ClasseJudicial | Sem @BatchSize, cada nivel = N queries |

### Mitigacao Existente (Parcial)

```java
// hibernate.default_batch_fetch_size = 32 (global)
// JOIN FETCH em queries especificas
// DTO Projections para listagens
// Comentario revelador no codigo:
// "usando fetch eager para evitar as consultas N + 1"
// "TODO configurar cache de segundo nivel para mitigar o N + 1"
```

---

## 7. Quartz - Jobs Problematicos

### Riscos Identificados

| Problema | Causa | Impacto |
|---|---|---|
| Jobs duplicados | Sem isClustered em multiplos nodes | Mesmo job executa N vezes |
| Job lento bloqueia pool | threadCount=20, job com query pesada | Outros jobs atrasam |
| Misfire acumulado | misfireThreshold=5min, server reinicia | Todos os jobs atrasados executam juntos |
| JobStoreCMT | Job participa da transacao JTA | Conexao do pool presa durante execucao |
| Sem monitoramento | Falha apenas no log | Ninguem percebe job falhando |

### Jobs Criticos

| Job | Risco se Falhar |
|---|---|
| Indexacao Elasticsearch | Pesquisa retorna resultados desatualizados |
| Envio Intimacao INSS | Intimacoes nao enviadas (prazo) |
| AMQP Reenvio | Mensagens perdidas para PJe 2.0 |
| Boletim Estatistico | Estatisticas incorretas |
| SecurityToken Cleanup | Tokens expirados acumulam no banco |

---

## 8. Queries Criticas (Performance)

### Filtros de Seguranca (Row-Level)

```
Problema: Cada query em ProcessoTrf pode ter ate 10 subqueries
Filtro PROCURADOR: 6 UNIONs com 5+ JOINs cada
Filtro SEGREDO_JUSTICA: 3 UNIONs + condicao de localizacao

Impacto: Listagens com 20+ processos podem levar 3-10 segundos
Pior caso: Procurador com muitas entidades -> timeout
```

### DistribuicaoService (2500+ linhas)

```
Problema: Logica complexa de distribuicao com multiplas queries
- Calcula pesos por parte
- Verifica prevencao (queries em outros tribunais)
- Sorteia orgao julgador
- Tudo em uma unica transacao

Impacto: Distribuicao pode demorar 5-30 segundos por processo
```

### Sessao de Julgamento (12 JOIN FETCH)

```java
// SessaoJulgamentoService.java - query com 12 join fetches
"select s from Sessao s"
+ " left join fetch s.sessaoPautaProcessoTrfList pauta"
+ " left join fetch pauta.processoTrf processoTrf"
+ " left join fetch processoTrf.processo processo"
// ... mais 8 joins

// Impacto: Carrega sessao inteira na memoria (pode ser 100+ processos)
```

---

## 9. Telas Lentas Conhecidas

| Tela | Causa | Tempo Estimado |
|---|---|---|
| **Painel do Usuario** | N+1 em partes + filtros de seguranca | 2-5s |
| **Sessao de Julgamento** | 12 JOIN FETCH + centenas de processos | 5-15s |
| **Distribuicao** | Calculo de pesos + prevencao | 5-30s |
| **Autos Digitais** | Carrega todos os documentos do processo | 3-10s |
| **Consulta Publica** | Sem cache, filtros complexos | 2-5s |
| **Cadastro de Processo** | Consulta Receita + OAB + validacoes | 3-10s |
| **Redistribuicao em Lote** | Processa N processos sequencialmente | 30s-5min |
| **Fechamento de Pauta** | Carrega todos os processos da sessao | 5-20s |

---

## 10. Lista Priorizada de Riscos

### Prioridade 1 (Impacto Critico - Afeta Todos os Usuarios)

| # | Problema | Frequencia | Impacto | Causa Raiz |
|---|---|---|---|---|
| 1 | **Pool de conexoes esgotado** | Diario (pico) | Sistema para | max-pool-size=10 |
| 2 | **Processos em limbo (jBPM)** | Semanal | Processo inacessivel | Deploy de fluxo + concorrencia |
| 3 | **ViewExpiredException** | Diario | UX ruim, perda de trabalho | 4 views max + timeout 10min |
| 4 | **N+1 no painel** | Cada request | Lentidao generalizada | EAGER em ProcessoParte |
| 5 | **Memory leak em sessao julgamento** | Durante sessoes | OOM possivel | EntityManager sem clear |

### Prioridade 2 (Impacto Alto - Afeta Funcionalidades Especificas)

| # | Problema | Frequencia | Impacto | Causa Raiz |
|---|---|---|---|---|
| 6 | **LazyInitializationException** | Diario | Erro para usuario | Entidades detached do jBPM |
| 7 | **Distribuicao lenta** | Cada autuacao | Fila de processos | Query complexa + prevencao |
| 8 | **Quartz jobs duplicados** | Em cluster | Dados inconsistentes | Sem isClustered |
| 9 | **Filtros de seguranca lentos** | Cada listagem | Timeout para procuradores | 6 UNIONs no filtro |
| 10 | **Concorrencia em prevencao** | Simultaneo | Serializa operacoes | synchronized static |

### Prioridade 3 (Impacto Medio - Degradacao Gradual)

| # | Problema | Frequencia | Impacto | Causa Raiz |
|---|---|---|---|---|
| 11 | **jbpm_variableinstance cresce** | Continuo | Disco + queries lentas | Nunca limpa variaveis |
| 12 | **tb_log cresce indefinidamente** | Continuo | Disco + backup lento | Sem politica de retencao |
| 13 | **Sessoes HTTP sem limite** | Pico | Memoria do servidor | Sem max-sessions |
| 14 | **RabbitMQ dead letter** | Quando falha | Eventos perdidos | connection.required=false |
| 15 | **Prepared statement sem cache** | Cada query | Overhead no banco | cache-size=0 |

---

## 11. Componentes Mais Instaveis

| Componente | Problemas Associados | Complexidade |
|---|---|---|
| **ProcessoTrf** (God Entity) | N+1, lazy, memoria, 4000 linhas | Extrema |
| **DistribuicaoService** | Performance, concorrencia, 2500 linhas | Extrema |
| **TaskInstanceHome** | Lazy, jBPM, variaveis, concorrencia | Alta |
| **JbpmUtil** | LazyInit, serializacao, cache, sessao | Alta |
| **Authenticator** | Sessao, SSO, certificado, 1500+ linhas | Alta |
| **SessaoJulgamentoService** | Memoria, queries pesadas, composicao | Alta |
| **PrevencaoService** | Concorrencia, synchronized, queries | Alta |
| **FluxoHome/ProcessBuilder** | Deploy, migracao, XML parsing | Media |
| **ControleFiltros** | Filtros de seguranca, performance | Media |
| **EntityList** | Sem limite, queries sem filtro | Media |

---

## 12. Recomendacoes Imediatas

| # | Acao | Esforco | Impacto |
|---|---|---|---|
| 1 | Aumentar pool para 50+ conexoes | Baixo | Elimina connection timeout |
| 2 | Remover EAGER de ProcessoParte | Medio | Reduz N+1 em 80% |
| 3 | Aumentar numberOfViewsInSession para 10 | Baixo | Reduz ViewExpiredException |
| 4 | Habilitar isClustered no Quartz | Baixo | Elimina jobs duplicados |
| 5 | Adicionar @BatchSize(10) em colecoes criticas | Medio | Reduz N+1 |
| 6 | Habilitar prepared-statement-cache (100) | Baixo | Reduz overhead no banco |
| 7 | Reduzir conversation-timeout para 5 min | Baixo | Reduz memoria |
| 8 | Criar indice parcial em in_ativo=true | Baixo | Acelera queries com soft delete |
| 9 | Monitorar dead letter queue do RabbitMQ | Baixo | Detecta mensagens perdidas |
| 10 | Implementar politica de retencao em tb_log | Medio | Controla crescimento do banco |
