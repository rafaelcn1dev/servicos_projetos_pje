---
inclusion: manual
---
# Infraestrutura e Observabilidade - PJe (v2.11.1.0)

## 1. Datasource Pools

### Pools Configurados (standalone-full.xml)

| Pool | JNDI | Tipo | Min | Max | Banco | Funcao |
|---|---|---|---|---|---|---|
| `pje_pool` | `java:/pjeDS` | XA | 1 | 10 | pje | Principal (processos, pessoas, docs) |
| `pje_log_pool` | `java:/pjeLogDS` | XA | 1 | 10 | pje-log | Auditoria (tb_log, tb_log_detalhe) |
| `pje_bin_pool` | `java:/PJE_DESCANSO_BIN_DS` | XA | 1 | 10 | pje-bin | Binarios (documentos PDF) |
| `pjeQuartzDS` | `java:/pjeQuartzDS` | XA | 1 | 10 | pje | Quartz (agendamentos JTA) |
| `pjeQuartzNMDS` | `java:/pjeQuartzNMDS` | Non-XA | 5 | 10 | pje | Quartz (non-managed) |

### Configuracao dos Pools

```xml
<xa-datasource jndi-name="java:/pjeDS" pool-name="pje_pool">
    <xa-pool>
        <min-pool-size>${env.PJE_DS_MIN_POOL_SIZE:1}</min-pool-size>
        <max-pool-size>${env.PJE_DS_MAX_POOL_SIZE:10}</max-pool-size>
        <prefill>${env.PJE_DS_PREFILL:true}</prefill>
    </xa-pool>
    <new-connection-sql>set search_path=client,core,jt,criminal,public,acl</new-connection-sql>
    <validation>
        <check-valid-connection-sql>select 1</check-valid-connection-sql>
        <validate-on-match>true</validate-on-match>
        <background-validation>true</background-validation>
        <background-validation-millis>10000</background-validation-millis>
    </validation>
    <statement>
        <prepared-statement-cache-size>0</prepared-statement-cache-size>
        <share-prepared-statements>false</share-prepared-statements>
    </statement>
</xa-datasource>
```

### Riscos dos Pools

| Risco | Detalhe | Impacto |
|---|---|---|
| **Max pool = 10 (default)** | Em producao com 200+ usuarios simultaneos, 10 conexoes e insuficiente | Connection timeout, requests enfileirados |
| **prepared-statement-cache-size = 0** | Sem cache de prepared statements | Cada query recompilada no banco |
| **XA para tudo** | Overhead de 2-phase commit mesmo sem necessidade | Latencia adicional em cada transacao |
| **Sem idle-timeout** | Conexoes ociosas nao sao liberadas | Pool pode ficar cheio com conexoes mortas |
| **validate-on-match = true** | Valida conexao a cada uso (SELECT 1) | 1 roundtrip extra por operacao |

---

## 2. Logging

### Configuracao WildFly (standalone-full.xml)

```xml
<subsystem xmlns="urn:jboss:domain:logging:7.0">
    <console-handler name="CONSOLE">
        <level name="INFO"/>
    </console-handler>
    <periodic-rotating-file-handler name="FILE" autoflush="true">
        <file relative-to="jboss.server.log.dir" path="server.log"/>
        <suffix value=".yyyy-MM-dd"/>
    </periodic-rotating-file-handler>
    <root-logger>
        <level name="INFO"/>
        <handlers>
            <handler name="CONSOLE"/>
            <handler name="FILE"/>
        </handlers>
    </root-logger>
    <formatter name="PATTERN">
        <pattern-formatter pattern="%d{yyyy-MM-dd HH:mm:ss,SSS} %-5p [%X{cpfUsuarioLogado}] [%c] (%t) %s%e%n"/>
    </formatter>
</subsystem>
```

### Caracteristicas do Logging

| Aspecto | Configuracao |
|---|---|
| **Framework** | JBoss Logging (WildFly built-in) |
| **Nivel root** | INFO |
| **Appenders** | CONSOLE + FILE (rotacao diaria) |
| **MDC** | `cpfUsuarioLogado` (identifica usuario no log) |
| **Rotacao** | Diaria (suffix .yyyy-MM-dd) |
| **Autoflush** | true (grava imediatamente) |
| **Categorias especiais** | com.arjuna=WARN, sun.rmi=WARN |

### Logging na Aplicacao (Seam)

```java
// Padrao no codigo PJe:
@Logger
protected Log logger;

// Uso:
logger.debug("Mensagem", exception);
logger.info("Operacao realizada");
logger.error("Erro critico", exception);
```

### Riscos de Logging

| Risco | Impacto |
|---|---|
| **Sem limite de tamanho** | server.log pode crescer indefinidamente |
| **autoflush=true** | I/O sincrono em cada log (performance) |
| **Sem log estruturado** | Dificil parsear para ferramentas (ELK, Splunk) |
| **hibernate.show_sql=true (dev)** | Se ativado em producao: log explode |
| **Sem rate limiting** | Excecao em loop pode gerar GB de log |

---

## 3. JavaMelody (Monitoramento)

### Configuracao (web.xml + pom.xml)

```xml
<!-- web.xml -->
<filter>
    <filter-name>javamelody</filter-name>
    <filter-class>net.bull.javamelody.MonitoringFilter</filter-class>
    <init-param><param-name>disabled</param-name>
        <param-value>${javamelody.disabled}</param-value></init-param>
    <init-param><param-name>log</param-name>
        <param-value>${javamelody.log}</param-value></init-param>
    <init-param><param-name>datasources</param-name>
        <param-value>${javamelody.datasources}</param-value></init-param>
    <init-param><param-name>authorized-users</param-name>
        <param-value>${javamelody.usuariosenha}</param-value></init-param>
    <init-param><param-name>storage-directory</param-name>
        <param-value>${javamelody.storage}</param-value></init-param>
    <init-param><param-name>obsolete-graphs-days</param-name>
        <param-value>90</param-value></init-param>
    <init-param><param-name>obsolete-stats-days</param-name>
        <param-value>180</param-value></init-param>
</filter>
```

### Profiles

| Profile | javamelody.disabled | Credenciais | Storage |
|---|---|---|---|
| Default (dev) | `true` | — | — |
| TJPE (producao) | `false` | `javamelody:javam310dy` | `/sistemas/pje/javamelody` |

### Metricas Disponiveis

- Tempo de resposta HTTP (por URL)
- Queries SQL (tempo, contagem, mais lentas)
- Uso de memoria (heap, non-heap)
- Threads (ativas, bloqueadas, deadlocks)
- Sessoes HTTP (contagem, tamanho)
- Conexoes JDBC (pool usage)
- Erros (excecoes por tipo)
- CPU usage

### Acesso

```
URL: /monitoring
Autenticacao: Basic Auth (javamelody:javam310dy)
```

---

## 4. Quartz (Agendamento)

### Configuracao (pom.xml properties)

```xml
<pje.quartz>true</pje.quartz>
<org.quartz.jobStore.class>org.quartz.impl.jdbcjobstore.JobStoreCMT</org.quartz.jobStore.class>
<org.quartz.jobStore.driverDelegateClass>org.quartz.impl.jdbcjobstore.PostgreSQLDelegate</org.quartz.jobStore.driverDelegateClass>
<org.quartz.scheduler.instanceId>AUTO</org.quartz.scheduler.instanceId>
<org.quartz.threadPool.threadCount>20</org.quartz.threadPool.threadCount>
<org.quartz.jobStore.misfireThreshold>300000</org.quartz.jobStore.misfireThreshold>
```

### Integracao com Seam

```xml
<!-- components.xml -->
<async:quartz-dispatcher />
```

### Profiles de Quartz

| Profile | Quartz Ativo | Threads | Uso |
|---|---|---|---|
| Default | true | 20 | Node padrao |
| `nodeusuario` | false | 1 | Node sem jobs |
| `nodeagendamento` | true | 50 | Node dedicado a jobs |

### Jobs Identificados

| Job | Classe | Funcao |
|---|---|---|
| Pesquisa/Indexacao | `PesquisaService` | Indexacao Elasticsearch |
| Envio Intimacao INSS | `JobPrevjudEnvioIntimacao` | Integracoes previdenciarias |
| Juntada Intimacao INSS | `JobPrevjudJuntadaIntimacao` | Juntada automatica |
| Consolidador Documentos | `ConsolidadorDocumentosService` | Recuperacao diferida |
| AMQP Reenvio | `AMQPService` | Reenvio de mensagens com erro |
| Boletim Estatistico | `GeradorBoletimTrigger` | Estatisticas mensais |
| SecurityToken Cleanup | `SecurityTokenControler` | Limpeza de tokens expirados |

### Riscos do Quartz

| Risco | Impacto |
|---|---|
| **misfireThreshold = 5 min** | Jobs atrasados podem acumular e executar todos de uma vez |
| **JobStoreCMT** | Jobs participam da transacao JTA (podem bloquear conexoes) |
| **20 threads default** | Se jobs sao lentos, fila cresce |
| **Sem monitoramento de jobs** | Falhas silenciosas (apenas log) |
| **Cluster sem isClustered** | Em multiplos nodes, jobs podem executar duplicados |

---

## 5. RabbitMQ (Mensageria)

### Configuracao (pom.xml properties)

```xml
<pje2.cloud.rabbit.host>localhost</pje2.cloud.rabbit.host>
<pje2.cloud.rabbit.port>5672</pje2.cloud.rabbit.port>
<pje2.cloud.rabbit.virtualHost>/</pje2.cloud.rabbit.virtualHost>
<pje2.cloud.rabbit.username>guest</pje2.cloud.rabbit.username>
<pje2.cloud.rabbit.password>guest</pje2.cloud.rabbit.password>
<pje2.cloud.rabbit.exchangeName>pje.exchange</pje2.cloud.rabbit.exchangeName>
<pje2.cloud.rabbit.queueName>pje.legacy</pje2.cloud.rabbit.queueName>
<pje2.cloud.rabbit.deadLetterExchangeName>pje.exchange.error</pje2.cloud.rabbit.deadLetterExchangeName>
<pje2.cloud.rabbit.publishMessages>true</pje2.cloud.rabbit.publishMessages>
<pje2.cloud.rabbit.asynchronousMessages>false</pje2.cloud.rabbit.asynchronousMessages>
<pje2.cloud.rabbit.consumer.maxDeliveryMessages>2</pje2.cloud.rabbit.consumer.maxDeliveryMessages>
<pje2.cloud.rabbit.connection.required>false</pje2.cloud.rabbit.connection.required>
```

### Componentes

| Componente | Classe | Funcao |
|---|---|---|
| `AMQPService` | Scope APPLICATION | Gerencia conexao RabbitMQ |
| `MensagemAMQPService` | Scope APPLICATION | Publica mensagens |
| `RabbitMQClient` | — | Cliente de conexao |
| `BaseConsumer` | — | Base para consumers |
| `EnvioEmailConsumer` | — | Processa emails |
| `NomeacaoPeritoConsumer` | — | Processa nomeacoes |

### Filas e Exchanges

| Exchange | Tipo | Fila | Funcao |
|---|---|---|---|
| `pje.exchange` | Topic | `pje.legacy` | Eventos do PJe Legacy |
| `pje.exchange.error` | Topic | (dead letter) | Mensagens com erro |

### Riscos do RabbitMQ

| Risco | Impacto |
|---|---|
| **connection.required = false** | Se RabbitMQ cair, sistema continua sem mensageria (silencioso) |
| **maxDeliveryMessages = 2** | Apos 2 tentativas, mensagem vai para dead letter |
| **asynchronousMessages = false** | Publicacao sincrona (bloqueia thread) |
| **Credenciais guest/guest** | Inseguro se exposto |
| **Sem monitoramento de fila** | Dead letter pode acumular sem alerta |

---

## 6. Threads e Concorrencia

### Thread Pools (standalone-full.xml)

| Pool | Max Threads | Uso |
|---|---|---|
| EJB default | 10 | Async EJB |
| Batch (JBeret) | 10 | Batch jobs |
| Quartz | 20 (ou 50 em nodeagendamento) | Jobs agendados |
| Undertow (HTTP) | (default WildFly ~200) | Requests HTTP |
| Managed Executor | (default) | EE Concurrency |

### Concorrencia na Aplicacao

| Mecanismo | Configuracao | Risco |
|---|---|---|
| Seam concurrent-request-timeout | 5000ms | AJAX simultaneo bloqueia |
| Conversation timeout | 600000ms (10 min) | Memoria acumulada |
| Quartz threads | 20 | Jobs lentos bloqueiam fila |
| RabbitMQ consumers | 1 por tipo | Processamento sequencial |
| Atmosphere (push) | 20 threads broadcast | Pode saturar com muitos usuarios |

---

## 7. Caches

### Hibernate (persistence.xml)

```xml
<!-- Default: cache DESABILITADO -->
<property name="hibernate.cache.use_second_level_cache" value="false"/>
<property name="hibernate.cache.use_query_cache" value="false"/>

<!-- Com profile UseEhCache: -->
<property name="hibernate.cache.region.factory_class"
    value="net.sf.ehcache.hibernate.EhCacheRegionFactory"/>
<property name="hibernate.cache.use_second_level_cache" value="true"/>
<property name="hibernate.cache.use_query_cache" value="true"/>

<!-- Com profile UseCacheInfinispan: -->
<property name="hibernate.cache.region.factory_class"
    value="org.hibernate.cache.infinispan.InfinispanRegionFactory"/>
```

### Entidades Cacheadas (@Cacheable)

| Entidade | Cache Region | Estrategia |
|---|---|---|
| `UsuarioLogin` | default | ENABLE_SELECTIVE |
| `Usuario` | default | ENABLE_SELECTIVE |
| `Pessoa` | default | ENABLE_SELECTIVE |
| `ProcessoParte` | FechamentoPautaSessaoJulgamento | TRANSACTIONAL |
| `Papel` | default | ENABLE_SELECTIVE |

### Caches Aplicacionais

| Cache | Tipo | Conteudo |
|---|---|---|
| Seam Conversation cache | EntityQuery results | Resultados de listagens |
| jBPM sanitizedCache | ConcurrentHashMap (JVM) | Variaveis ja validadas (max 500k) |
| Menu (SESSION) | Objeto em sessao | Estrutura de menu |
| Suggest beans (SESSION) | Objetos em sessao | Resultados de autocomplete |
| Arvores hierarquicas | JOIN FETCH em SESSION | Assuntos, Classes, TipoPessoa |

### Riscos de Cache

| Risco | Impacto |
|---|---|
| **Cache desabilitado por default** | Sem 2nd level cache em dev/homologacao |
| **Sem invalidacao entre nodes** | Em cluster, cache local pode ficar stale |
| **jBPM cache sem limite efetivo** | 500k entries x ~100 bytes = ~50MB por JVM |
| **SESSION caches sem TTL** | Dados ficam ate logout |

---

## 8. Configuracoes WildFly

### Subsistemas Ativos

| Subsistema | Versao | Funcao |
|---|---|---|
| Undertow | — | HTTP server |
| EJB3 | 5.0 | Container EJB |
| JPA | — | Persistence |
| JSF | — | JavaServer Faces |
| Transactions | — | JTA |
| Datasources | 5.0 | Connection pools |
| Infinispan | — | Cache distribuido |
| Messaging (ActiveMQ) | — | JMS (nao usado pelo PJe) |
| Batch (JBeret) | 2.0 | Batch processing |
| Security (Elytron) | 7.0 | Security framework |
| Logging | 7.0 | Log management |

### Deployment Scanner

```xml
<deployment-scanner path="deployments"
    scan-interval="5000"
    runtime-failure-causes-rollback="false"/>
```

### Infinispan (Session Clustering)

```xml
<infinispan-session-management name="default"
    granularity="SESSION"
    cache-container="web">
    <primary-owner-affinity/>
</infinispan-session-management>
```

---

## 9. Pontos Criticos de Producao

### Top 10 Riscos Operacionais

| # | Risco | Severidade | Mitigacao |
|---|---|---|---|
| 1 | **Pool de conexoes = 10** | CRITICO | Aumentar para 50-100 em producao |
| 2 | **Sem prepared statement cache** | ALTO | Habilitar cache (size=100+) |
| 3 | **Quartz sem cluster mode** | ALTO | Habilitar isClustered=true |
| 4 | **Log sem rotacao por tamanho** | MEDIO | Adicionar max-size + max-backup |
| 5 | **RabbitMQ connection.required=false** | MEDIO | Monitorar dead letter queue |
| 6 | **JavaMelody com credencial fraca** | MEDIO | Trocar senha, restringir IP |
| 7 | **Sessoes HTTP sem limite** | ALTO | Configurar max-sessions |
| 8 | **Conversation timeout 10 min** | ALTO | Reduzir para 5 min |
| 9 | **validate-on-match em todos os pools** | MEDIO | Usar apenas background-validation |
| 10 | **Sem health check automatizado** | MEDIO | Implementar /health endpoint |

### Checklist de Producao

```
[ ] Pool pjeDS: max-pool-size >= 50
[ ] Pool pjeLogDS: max-pool-size >= 20
[ ] Pool pjeBinDS: max-pool-size >= 20
[ ] Quartz: isClustered=true (se multiplos nodes)
[ ] Quartz: threadCount adequado ao volume de jobs
[ ] RabbitMQ: connection.required=true
[ ] RabbitMQ: monitoramento de dead letter
[ ] JavaMelody: senha forte, IP restrito
[ ] Logging: rotacao por tamanho (max 500MB)
[ ] Logging: hibernate.show_sql=false
[ ] Cache: 2nd level habilitado (EhCache ou Infinispan)
[ ] JVM: -Xmx adequado (minimo 4GB para 200 usuarios)
[ ] JVM: GC tuning (G1GC recomendado)
[ ] Monitoramento: alertas de pool exhaustion
[ ] Monitoramento: alertas de memoria > 80%
[ ] Monitoramento: alertas de thread deadlock
[ ] Backup: javamelody storage
[ ] Backup: indices Hibernate Search
```

---

## 10. Arquitetura de Deploy

### Dockerfile

```dockerfile
FROM registry.cnj.jus.br/pje2/pje2-infraestrutura/pje-wildfly:18.0.1.Final

ADD ./.config/cacerts /etc/pki/ca-trust/extracted/java/cacerts
USER jboss
RUN touch $JBOSS_HOME/standalone/deployments/pje.war.dodeploy
ADD --chown=jboss:jboss ./pje-web/target/pje/ $JBOSS_HOME/standalone/deployments/pje.war
ADD --chown=jboss:jboss ./pje-web/src/main/resources/META-INF/autoridadesCertificadoras \
    $JBOSS_HOME/standalone/deployments/pje.war/WEB-INF/classes/META-INF/autoridadesCertificadoras
```

### Topologia de Nodes

| Node | Profile | Quartz | Funcao |
|---|---|---|---|
| Node Usuario | `nodeusuario` | OFF (1 thread) | Atende requests de usuarios |
| Node Agendamento | `nodeagendamento` | ON (50 threads) | Executa jobs |
| Node Integracao | `nodeintegracao` | — | Integracao com externos |

### Variaveis de Ambiente

```bash
# Datasource principal
PJE_DS_DB_HOST=localhost
PJE_DS_DB_PORT=5432
PJE_DS_DB_NAME=pje
PJE_DS_DB_USER=postgres
PJE_DS_DB_PASS=postgres
PJE_DS_MIN_POOL_SIZE=1
PJE_DS_MAX_POOL_SIZE=10

# Datasource de log
PJE_LOG_DS_DB_HOST=localhost
PJE_LOG_DS_DB_NAME=pje-log

# Datasource de binarios
PJE_BIN_DS_DB_HOST=localhost
PJE_BIN_DS_DB_NAME=pje-bin

# Quartz
PJE_QUARTZ_DS_DB_HOST=localhost
PJE_QUARTZ_NMDS_DB_HOST=localhost
```

---

## 11. Metricas Recomendadas para Monitoramento

| Metrica | Fonte | Alerta |
|---|---|---|
| Pool connections in use | WildFly JMX / JavaMelody | > 80% do max |
| Pool wait count | WildFly JMX | > 0 (conexoes esperando) |
| Heap memory used | JVM | > 80% do Xmx |
| GC pause time | JVM | > 500ms |
| HTTP response time (p95) | JavaMelody | > 3s |
| Active sessions | WildFly | > 500 |
| Quartz jobs failed | Log parsing | > 0 |
| RabbitMQ dead letter count | RabbitMQ management | > 0 |
| Thread count | JVM | > 500 |
| Blocked threads | JVM | > 0 |
| SQL slow queries (> 1s) | JavaMelody | > 10/min |
| Error rate (5xx) | Undertow | > 1% |
| Conversation count | Seam (custom) | > 1000 |
| EntityManager objects | Hibernate stats | > 10000 por sessao |
