# Arquitetura do Sistema - PJe (v2.11.1.0)

## Padrão Arquitetural

O PJe segue uma arquitetura **monolítica em camadas** baseada no framework **JBoss Seam 2**, com variações do padrão MVC adaptado para JSF:

```
┌─────────────────────────────────────────────────────────────────┐
│                        APRESENTAÇÃO                              │
│  JSF 1.2 + Facelets + RichFaces 3.3 (.xhtml)                   │
│  Angular (parcial, em /ng/ e /ng2/)                             │
└──────────────────────────────┬──────────────────────────────────┘
                               │ EL Expressions (#{bean.method})
┌──────────────────────────────▼──────────────────────────────────┐
│                     CONTROLADORES (Seam)                         │
│  Home (conversation scope) → lógica de tela                     │
│  Action (event scope) → ações pontuais                          │
│  View (conversation scope) → backing beans                      │
└──────────────────────────────┬──────────────────────────────────┘
                               │ @In (injeção Seam)
┌──────────────────────────────▼──────────────────────────────────┐
│                     NEGÓCIO / SERVIÇOS                           │
│  Service (event/application scope) → regras de negócio          │
│  Manager (event scope) → operações CRUD + lógica                │
└──────────────────────────────┬──────────────────────────────────┘
                               │ @In (injeção Seam)
┌──────────────────────────────▼──────────────────────────────────┐
│                     ACESSO A DADOS                               │
│  BaseDAO<E> (event scope) → DAOs tipados                        │
│  GenericDAO (event scope) → operações genéricas                 │
└──────────────────────────────┬──────────────────────────────────┘
                               │ EntityManager (conversation scope)
┌──────────────────────────────▼──────────────────────────────────┐
│                     PERSISTÊNCIA                                 │
│  Hibernate 4.3 / JPA 2.0                                        │
│  Entidades em pje-comum (300+ classes)                          │
│  PostgreSQL                                                      │
└─────────────────────────────────────────────────────────────────┘
```

## Fluxo Completo de uma Requisição

```
[Browser] → HTTP Request (*.seam)
    │
    ▼
[WildFly 18] → Servlet Container
    │
    ▼
[Filters] → JavaMelody → Profiler → Seam Filter → CORS → Keycloak → REST/SOAP
    │
    ▼
[JSF Lifecycle] → FacesServlet → Restore View → Apply Request → Invoke Application
    │
    ▼
[XHTML Page] → EL Expression #{gestaoDiretoriasServidorHome.buscarPorCpf()}
    │
    ▼
[Home/Action] → @Name("gestaoDiretoriasServidorHome") @Scope(CONVERSATION)
    │           → Seam injeta DAO via @In(create=true)
    │           → Lógica de apresentação + validação
    │           → FacesMessages para feedback ao usuário
    │
    ▼
[DAO] → @Name("gestaoDiretoriasServidorDAO") @Scope(EVENT)
    │  → extends BaseDAO<GestaoDiretoriasServidor>
    │  → EntityManager injetado via @In (Seam managed-persistence-context)
    │  → Queries JPQL manuais (StringBuilder)
    │
    ▼
[EntityManager] → Seam managed-persistence-context (CONVERSATION scope)
    │            → flush-mode: MANUAL (flush explícito necessário)
    │
    ▼
[Hibernate] → SQL → PostgreSQL
    │
    ▼
[Response] → JSF Render Response → XHTML → HTML → Browser
```

## Como JSF Chama Services

O JSF **não chama Services diretamente** na maioria dos casos. O fluxo padrão é:

```
XHTML → #{home.metodo()} → Home injeta DAO → DAO acessa EntityManager
```

Porém, em casos mais complexos:

```
XHTML → #{home.metodo()} → Home injeta Service → Service injeta DAO/Manager
```

### Mecanismo de Injeção (Seam Bijection)

```java
// No XHTML - EL Expression
#{gestaoDiretoriasServidorHome.buscarPorCpf()}

// No Home - Seam injeta o DAO automaticamente
@Name("gestaoDiretoriasServidorHome")
@Scope(ScopeType.CONVERSATION)
public class GestaoDiretoriasServidorHome {
    
    @In(create = true)  // Seam cria e injeta por nome
    private GestaoDiretoriasServidorDAO gestaoDiretoriasServidorDAO;
}
```

## Como Services Acessam Persistência

Existem **dois caminhos** para acessar dados:

### Caminho 1: Via BaseDAO (tipado)

```java
@Name("gestaoDiretoriasServidorDAO")
public class GestaoDiretoriasServidorDAO extends BaseDAO<GestaoDiretoriasServidor> {
    // EntityManager herdado de BaseDAO via @In
    // Métodos: persist(), merge(), remove(), find(), flush(), list(Search)
}
```

### Caminho 2: Via GenericDAO/GenericManager (genérico)

```java
@Name("genericManager")
@Scope(ScopeType.EVENT)
public class GenericManager {
    @In
    private GenericDAO genericDAO;  // Delega para GenericDAO
    
    public <T> T persist(T o) { return genericDAO.persist(o); }
}
```

### Hierarquia de Acesso a Dados

```
BaseDAO<E>          → DAO tipado, queries específicas, Search API
    ↑ extends
GestaoDiretoriasServidorDAO  → Queries de negócio específicas

GenericDAO          → Operações CRUD genéricas (persist, merge, remove)
    ↑ @In
GenericManager      → Fachada para GenericDAO
    ↑ extends
SessaoManager, VotoManager, etc.  → Managers de domínio
```

## Gerenciamento Transacional

### EntityManager com Flush Manual

```xml
<!-- components.xml -->
<core:manager default-flush-mode="MANUAL" />
<persistence:managed-persistence-context
    auto-create="true" 
    name="entityManager" 
    persistence-unit-jndi-name="java:/${pjepersistenceunit.name}" />
```

**Implicações:**
- O EntityManager tem escopo de **CONVERSAÇÃO** (Seam managed)
- Flush mode é **MANUAL** — mudanças só vão ao banco com `flush()` explícito
- Transações são gerenciadas pelo **container JTA** (WildFly)
- Cada requisição HTTP participa de uma transação JTA
- O Seam faz flush automático no final da conversação (se não for MANUAL)

### Padrões Transacionais Encontrados

| Padrão | Uso | Onde |
|---|---|---|
| JTA Container-Managed | Padrão (cada request = 1 transação) | Todo o sistema |
| `@Transactional` (Seam) | Demarcação explícita em métodos | Services, REST endpoints, Consumers |
| `flush()` explícito | Forçar escrita no banco | DAOs e Homes |
| `UserTransaction` manual | Casos excepcionais (synchronized) | `PrevencaoServiceSynchronized` |

## Uso de CDI/Spring

### Não usa CDI nem Spring IoC

O projeto usa **exclusivamente JBoss Seam 2** como container de IoC:

| Anotação Seam | Equivalente CDI | Função |
|---|---|---|
| `@Name("bean")` | `@Named` | Registra componente no contexto |
| `@Scope(ScopeType.X)` | `@RequestScoped`, etc. | Define escopo de vida |
| `@In` | `@Inject` | Injeção de dependência (bijection) |
| `@Out` | — | Outjeção (expõe para contexto) |
| `@Create` | `@PostConstruct` | Inicialização |
| `@AutoCreate` | — | Cria automaticamente quando injetado |

### Spring Web (uso limitado)

Spring Web 3.0.3 está presente apenas para integração com ActiveMQ e Seam-IoC bridge, **não** como container principal.

## Uso de DAO/Repository

### Padrão DAO (não Repository)

O projeto usa o padrão **DAO clássico**, não Spring Data Repository:

```
BaseDAO<E>                    → Template Method pattern
├── getId(E) abstract         → Cada DAO implementa
├── persist(E)                → EntityManager.persist()
├── merge(E)                  → EntityManager.merge()
├── remove(E)                 → EntityManager.remove()
├── find(Object id)           → EntityManager.find()
├── findAll()                 → JPQL genérico
├── findByRange(...)          → Paginação
├── list(Search)              → Criteria-like API customizada
├── count(Search)             → Contagem
├── flush()                   → EntityManager.flush()
└── getSingleResult(Query)    → Tratamento de exceções
```

**Quantidade:** ~275 DAOs no pacote `br.jus.cnj.pje.business.dao`

### Queries

- **JPQL manual** via `StringBuilder` (predominante)
- **Search API customizada** (`br.jus.pje.search.Search`) — criteria builder próprio
- **Named Queries** (uso pontual via `GenericDAO.getNamedQuery`)
- **Sem Criteria API JPA** (não usa `CriteriaBuilder`)
- **Sem QueryDSL** ou similares

## Padrão de Exceções

### Hierarquia

```
Exception
├── PJeException (checked - base do projeto)
│   ├── PJeBusinessException (regras de negócio violadas)
│   ├── PjeRestClientException (erros de integração REST)
│   │   ├── PjeDomicilioOfflineException
│   │   ├── PjeDomicilioPessoaNaoEncontradaException
│   │   └── PjeDomicilioBuscaApiDesativadaException
│   ├── PJeRestException (erros REST genéricos)
│   ├── MuralException
│   ├── PessoaInvalidaException
│   ├── PessoaNaoEncontradaCacheException
│   └── BNMPException
│
├── PJeCheckException (validações de startup)
├── PrevencaoException (prevenção processual)
├── StatusUsuarioException (status de usuário)
│
RuntimeException
├── PJeRuntimeException (base runtime)
│   └── PJeDAOException (erros de persistência)
├── AplicationException (@ApplicationException rollback=true)
├── MovimentarFluxoException (@ApplicationException rollback=true)
├── AcessoNegadoException (@HttpError 403)
├── PessoaEspecializacaoException
├── BusinessException (CSJT)
├── PseException (PSE)
├── IntercomunicacaoException
├── PjeDocsException
└── ValidacaoEcartaException
```

### Padrão de Tratamento

```java
// No DAO - captura e relança
try {
    resultado = (E) query.getSingleResult();
} catch (NoResultException e) {
    logger.debug("Registro não encontrado", e);  // Silencia
} catch (NonUniqueResultException e) {
    logger.error(message, e);
    throw new IllegalStateException(message);    // Relança como runtime
}

// No Home - mensagem para o usuário
FacesMessages.instance().add(StatusMessage.Severity.WARN, "Mensagem...");

// Em Services - @ApplicationException com rollback
@ApplicationException(rollback = true, end = true)
public class AplicationException extends RuntimeException { }
```

## Padrão de Logging

### Framework: Seam Log (wrapper sobre JBoss Logging)

```java
// Injeção via anotação Seam
@Logger
protected Log logger;

// Uso
logger.debug("Mensagem debug", exception);
logger.info("Mensagem info");
logger.error("Mensagem erro", exception);
logger.warn("Mensagem warning");
```

### Não usa:
- SLF4J diretamente (apenas como dependência transitiva)
- Log4j diretamente
- java.util.logging

## Organização de Pacotes

### Padrão Misto (por camada + por funcionalidade)

```
pje-web/src/main/java/
├── br.com.infox/                    ← Empresa desenvolvedora (Infox)
│   ├── ibpm/home/                   ← Homes (controladores Seam)
│   ├── ibpm/action/                 ← Actions JSF
│   ├── ibpm/service/                ← Serviços BPM
│   ├── core/manager/                ← GenericManager
│   ├── core/dao/                    ← GenericDAO
│   ├── bpm/                         ← Motor BPM customizado
│   ├── editor/                      ← Editor de documentos
│   ├── security/                    ← Segurança
│   ├── listener/                    ← Hibernate listeners
│   └── seam/                        ← Extensões Seam
│
├── br.jus.cnj.pje/                  ← CNJ (Conselho Nacional de Justiça)
│   ├── business/dao/                ← DAOs (275 classes!)
│   ├── business/service/            ← Services de negócio
│   ├── business/dto/                ← DTOs
│   ├── servicos/                    ← Services (outra localização!)
│   ├── webservice/                  ← REST/SOAP endpoints
│   ├── intercomunicacao/            ← MNI
│   ├── integracao/pje2/             ← Integração PJe 2.0
│   ├── amqp/                        ← RabbitMQ
│   ├── nucleo/                      ← Core (exceções, filtros)
│   ├── criminal/                    ← Módulo criminal
│   ├── distribuicao/                ← Distribuição
│   └── security/                    ← SSO/Keycloak
│
├── br.com.jt.pje/                   ← Justiça do Trabalho
│   ├── manager/                     ← Managers JT
│   └── dao/                         ← DAOs JT
│
├── br.jus.csjt/                     ← CSJT
├── br.jus.tjpe/                     ← TJPE (customizações)
├── br.org.oab/                      ← OAB
└── br.gov.cjf/                      ← CJF
```

## Escopos dos Componentes Seam

| Componente | Escopo | Justificativa |
|---|---|---|
| Home | CONVERSATION | Mantém estado durante interação do usuário |
| Action | EVENT | Stateless, uma execução por request |
| Service | EVENT ou APPLICATION | Regras de negócio (stateless ou singleton) |
| Manager | EVENT | Operações CRUD com lógica |
| DAO (BaseDAO) | EVENT | Acesso a dados stateless |
| GenericDAO | EVENT | Operações genéricas |
| EntityManager | CONVERSATION | Gerenciado pelo Seam (persistence context longo) |

## Violações Arquiteturais

### 1. Camadas Misturadas no Home

```
PROBLEMA: Homes fazem acesso direto ao DAO sem passar por Service/Manager
EXEMPLO: GestaoDiretoriasServidorHome → GestaoDiretoriasServidorDAO (direto)
IMPACTO: Lógica de negócio espalhada entre Home e DAO
```

O padrão correto seria: `Home → Service → DAO`
O padrão real é: `Home → DAO` (bypass do Service)

### 2. Duplicação de Camadas de Serviço

```
PROBLEMA: Existem 3 locais para lógica de negócio:
  - br.jus.cnj.pje.servicos/     (Services)
  - br.jus.cnj.pje.business.service/ (Business Services)
  - br.com.jt.pje.manager/       (Managers)
IMPACTO: Confusão sobre onde colocar nova lógica
```

### 3. DAO com Lógica de Negócio

```
PROBLEMA: DAOs contêm lógica além de acesso a dados
EXEMPLO: BaseDAO tem Search API complexa, DAOs fazem validações
IMPACTO: Violação do Single Responsibility Principle
```

### 4. EntityManager com Escopo de Conversação + Flush Manual

```
PROBLEMA: EntityManager vive durante toda a conversação (pode ser longa)
         Flush manual exige que desenvolvedores lembrem de chamar flush()
IMPACTO: Memory leaks, objetos stale, bugs sutis de persistência
```

### 5. Múltiplos Pacotes Raiz sem Padrão Claro

```
PROBLEMA: 6+ pacotes raiz diferentes (br.com.infox, br.jus.cnj, br.com.jt, etc.)
IMPACTO: Difícil encontrar código, sem convenção clara de localização
```

### 6. Ausência de Interface nos Services

```
PROBLEMA: Services são classes concretas, não implementam interfaces
         (exceto casos pontuais como PrazosProcessuaisService/Impl)
IMPACTO: Dificulta testes unitários e substituição de implementações
```

## Acoplamentos Críticos

### 1. Acoplamento View ↔ DAO

```
XHTML → Home → DAO (sem camada de serviço intermediária)
```

A view conhece indiretamente a estrutura do DAO.

### 2. Acoplamento com Seam em Todas as Camadas

```
Toda classe usa: @Name, @In, @Scope, @Logger, @Transactional (Seam)
```

Impossível migrar para CDI/Spring sem reescrever tudo.

### 3. Acoplamento com ComponentUtil (Service Locator)

```java
// Anti-pattern: Service Locator em vez de injeção
ProcessoTrfHome processoTrfHome = ComponentUtil.getComponent("processoTrfHome");
```

Usado em classes estáticas e contextos onde Seam não injeta.

### 4. Acoplamento Entidades ↔ Hibernate Search

```
Entidades em pje-comum dependem de Hibernate Search annotations
pje-comum depende de hibernate-search-orm (deveria ser só JPA)
```

## Anti-Patterns Identificados

| Anti-Pattern | Onde | Descrição |
|---|---|---|
| **God Class** | BaseDAO (500+ linhas) | Faz queries, criteria, paginação, tudo |
| **Service Locator** | ComponentUtil.getComponent() | Lookup manual em vez de injeção |
| **Anemic Domain Model** | Entidades em pje-comum | Entidades são apenas getters/setters, sem comportamento |
| **String-based Queries** | Todos os DAOs | JPQL via StringBuilder, propenso a erros |
| **Catch-and-Swallow** | getSingleResult() | NoResultException silenciada, retorna null |
| **Feature Envy** | Homes acessando múltiplos DAOs | Home faz trabalho que deveria ser de um Service |
| **Primitive Obsession** | IDs como Integer/Long soltos | Sem Value Objects para CPF, número processo, etc. |
| **Large Class** | DistribuicaoService (2500+ linhas) | Classe com responsabilidades demais |
| **Inconsistent Naming** | Service vs Manager vs Home | Mesma responsabilidade, nomes diferentes |
| **Flush Everywhere** | `dao.flush()` espalhado | Flush manual em cada operação |

## Dependências Circulares Potenciais

### Não há dependência circular entre módulos Maven

```
pje-web → pje-comum (unidirecional)
```

### Há dependências circulares entre pacotes internos

```
br.com.infox.ibpm.home → br.jus.cnj.pje.business.dao
br.jus.cnj.pje.business.dao → br.jus.pje.nucleo.entidades (pje-comum)
br.jus.cnj.pje.servicos → br.com.infox.ibpm (ComponentUtil.getComponent)
br.com.infox.ibpm → br.jus.cnj.pje.servicos (@In)
```

O uso de `ComponentUtil.getComponent()` cria dependências implícitas que não aparecem nos imports mas existem em runtime.

## Mapa Arquitetural Completo

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              CLIENTE                                      │
│  Browser (JSF/RichFaces) │ Angular (ng/ng2) │ Mobile │ Outros Tribunais  │
└────────────┬─────────────────────┬──────────────────┬───────────────────┘
             │ HTTP                │ REST             │ SOAP
┌────────────▼─────────────────────▼──────────────────▼───────────────────┐
│                         WILDFLY 18.0.1                                    │
│  ┌─────────────────────────────────────────────────────────────────┐    │
│  │ FILTROS: JavaMelody → Profiler → Seam → CORS → Keycloak → REST │    │
│  └─────────────────────────────────────────────────────────────────┘    │
│                                                                          │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐                  │
│  │  JSF/Seam    │  │  REST API    │  │  SOAP/WS     │                  │
│  │  (*.seam)    │  │  (RESTEasy)  │  │  (CXF/MNI)   │                  │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘                  │
│         │                  │                  │                           │
│  ┌──────▼──────────────────▼──────────────────▼───────┐                 │
│  │              HOMES / ACTIONS / CONTROLLERS          │                 │
│  │  @Name @Scope(CONVERSATION/EVENT)                   │                 │
│  └──────────────────────────┬─────────────────────────┘                 │
│                             │                                            │
│  ┌──────────────────────────▼─────────────────────────┐                 │
│  │           SERVICES / MANAGERS                       │                 │
│  │  @Name @Scope(EVENT/APPLICATION)                    │                 │
│  │  @Transactional (quando necessário)                 │                 │
│  └──────────────────────────┬─────────────────────────┘                 │
│                             │                                            │
│  ┌──────────────────────────▼─────────────────────────┐                 │
│  │              DAOs (BaseDAO / GenericDAO)             │                 │
│  │  @Name @Scope(EVENT)                                │                 │
│  │  EntityManager @In (CONVERSATION scope)             │                 │
│  └──────────────────────────┬─────────────────────────┘                 │
│                             │                                            │
│  ┌──────────────────────────▼─────────────────────────┐                 │
│  │         HIBERNATE 4.3 / JPA 2.0                     │                 │
│  │  Entidades (pje-comum) │ Hibernate Search │ Flyway  │                 │
│  └──────────────────────────┬─────────────────────────┘                 │
│                             │                                            │
└─────────────────────────────┼────────────────────────────────────────────┘
                              │
┌─────────────────────────────▼────────────────────────────────────────────┐
│                         INFRAESTRUTURA                                    │
│                                                                           │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐  ┌────────────┐        │
│  │ PostgreSQL │  │  RabbitMQ  │  │  Keycloak  │  │   Eureka   │        │
│  │  (dados)   │  │ (mensagens)│  │   (SSO)    │  │ (discovery)│        │
│  └────────────┘  └────────────┘  └────────────┘  └────────────┘        │
│                                                                           │
│  ┌────────────┐  ┌────────────┐  ┌────────────┐                        │
│  │  Filesystem│  │   SMTP     │  │  Correios  │                        │
│  │  (índices) │  │  (e-mail)  │  │   (ECT)    │                        │
│  └────────────┘  └────────────┘  └────────────┘                        │
└───────────────────────────────────────────────────────────────────────────┘
```

## Resumo das Decisões Arquiteturais

| Decisão | Escolha | Consequência |
|---|---|---|
| IoC Container | Seam 2 (não CDI) | Lock-in total, impossível migrar incrementalmente |
| Persistência | Hibernate direto + JPA | Funciona, mas queries manuais são frágeis |
| Transação | JTA + Flush Manual | Controle fino, mas propenso a bugs |
| UI | JSF 1.2 + RichFaces | Obsoleto, difícil manter |
| Workflow | jBPM 3 embarcado | Funcional, mas sem suporte |
| Comunicação | SOAP (MNI) + REST (PJe 2.0) | Dual-stack para compatibilidade |
| Mensageria | RabbitMQ | Bridge para microserviços |
| Cache | Configurável (profiles) | Flexível, mas complexo |
| Busca | Hibernate Search + Lucene (filesystem) | Funcional, mas não escalável |
