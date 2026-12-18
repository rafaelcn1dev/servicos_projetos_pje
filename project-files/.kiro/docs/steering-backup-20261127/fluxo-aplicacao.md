# Fluxo Completo da Aplicacao - PJe (v2.11.1.0)

## 1. Ciclo de Vida de uma Requisicao JSF

### Fluxo HTTP Completo (Request -> Response)

```
[Browser] *.seam (POST/GET)
    |
    v
[WildFly 18] Servlet Container
    |
    v
[Cadeia de Filtros]
    [1] JavaMelody (monitoramento)
    [2] Profiler (TJPE)
    [3] Seam Filter (PjeFilter) -- gerencia conversacao, multipart
    [4] CORS Filter -- headers para REST
    [5] Log Filter -- logging
    [6] Keycloak Filter (SSO) -- autenticacao OIDC
    [7] REST Filter -- contexto REST
    |
    v
[FacesServlet] (url-pattern: *.seam)
    |
    v
[JSF Lifecycle - 6 fases]
    |
    |-- [1] RESTORE_VIEW
    |       Restaura arvore de componentes do ViewState
    |       Se nova view: cria arvore do template XHTML
    |       Seam: PhaseListener intercepta, verifica conversacao
    |
    |-- [2] APPLY_REQUEST_VALUES
    |       Decodifica valores dos componentes (input, select, etc.)
    |       RichFaces: processa a4j:region (renderRegionOnly)
    |
    |-- [3] PROCESS_VALIDATIONS
    |       Executa validadores (Hibernate Validator, required, etc.)
    |       Se erro: pula para RENDER_RESPONSE
    |
    |-- [4] UPDATE_MODEL_VALUES
    |       Atualiza beans via EL (#{home.campo} = valor)
    |       Seam Bijection: @In injeta, @Out expoe
    |
    |-- [5] INVOKE_APPLICATION
    |       Executa action (#{home.salvar()})
    |       Seam: intercepta com @Transactional se necessario
    |       Home -> Service/Manager -> DAO -> EntityManager
    |       Flush MANUAL: nao grava automaticamente
    |
    |-- [6] RENDER_RESPONSE
    |       Renderiza XHTML -> HTML
    |       Seam: resolve EL expressions
    |       RichFaces: renderiza apenas reRender targets (AJAX)
    |       Serializa ViewState (server-side, max 4 views)
    |
    v
[Response HTML/AJAX parcial]
```

### Diferenca entre Request Normal e AJAX (a4j)

```
REQUEST NORMAL (full page):
- Processa TODA a arvore de componentes
- Renderiza pagina inteira
- ViewState completo

REQUEST AJAX (a4j:commandButton):
- a4j:region limita processamento (renderRegionOnly=true)
- Apenas componentes dentro da region sao processados
- reRender="comp1,comp2" define o que re-renderizar
- Resposta parcial (XML com fragmentos HTML)
```

---

## 2. Gerenciamento de Conversacoes (Seam)

### Conceito

Uma conversacao Seam e um contexto que sobrevive a multiplos requests HTTP, mantendo estado entre eles. No PJe, o EntityManager vive dentro da conversacao.

### Configuracao (components.xml)

```xml
<core:manager
    concurrent-request-timeout="5000"
    conversation-id-parameter="cid"
    conversation-timeout="600000"
    default-flush-mode="MANUAL"
    parent-conversation-id-parameter="pid" />
```

### Ciclo de Vida da Conversacao

```
[Request 1] Usuario acessa pagina.seam
    |
    v
Seam cria CONVERSACAO TEMPORARIA (dura 1 request)
    - Se @Begin encontrado: promove para CONVERSACAO LONGA
    - Se nao: morre ao final do request
    |
    v
[Request 2] Usuario clica em botao (cid=123 no URL/form)
    |
    v
Seam restaura CONVERSACAO LONGA (id=123)
    - EntityManager restaurado (mesmos objetos managed)
    - Beans @Scope(CONVERSATION) restaurados
    - Timeout: 10 minutos de inatividade
    |
    v
[Request N] Usuario salva
    |
    v
Home.salvar() -> dao.flush() -> SQL executado
    - Se @End: conversacao encerrada
    - Se nao: continua viva ate timeout
    |
    v
[Timeout 10min] ou [Navegacao para outra pagina sem cid]
    |
    v
Conversacao DESTRUIDA
    - EntityManager fechado
    - Beans CONVERSATION descartados
    - Objetos managed desvinculados
```

### Tipos de Escopo no PJe

| Escopo | Duracao | Uso | Quantidade |
|---|---|---|---|
| EVENT | 1 request | DAOs, Services, Managers | ~300+ |
| CONVERSATION | N requests (ate 10min) | Homes, Actions, EntityManager | ~100+ |
| SESSION | Toda a sessao HTTP | Menu, Skin, Suggest, Auth | ~25 |
| APPLICATION | Vida da aplicacao | Singletons (AMQP, Pesquisa) | ~15 |

### Problema: Conversacao Longa + EntityManager

```
Request 1: busca 50 processos -> 50 objetos no EntityManager
Request 2: busca 30 partes -> 30 objetos adicionais
Request 3: busca documentos -> mais objetos
...
Request N: EntityManager com centenas de objetos managed
           Memoria cresce, dirty checking fica lento
           So libera apos 10 minutos de inatividade
```

---

## 3. Relacionamento Beans/Home

### Padrao de Camadas

```
XHTML (View)
    |  EL: #{gestaoDiretoriasServidorHome.buscarPorCpf()}
    v
HOME (Controller - CONVERSATION scope)
    |  @In(create=true) private GestaoDiretoriasServidorDAO dao;
    v
DAO (Data Access - EVENT scope)
    |  @In protected EntityManager entityManager; (CONVERSATION scope)
    v
EntityManager (Persistence Context - CONVERSATION scope)
    |  JPQL/HQL -> SQL
    v
PostgreSQL
```

### Injecao Seam (Bijection)

```java
// A cada request, Seam faz:
// 1. INJETA (@In) - busca componente no contexto ou cria
// 2. EXECUTA metodo
// 3. OUTJETA (@Out) - expoe valores para o contexto

@Name("gestaoDiretoriasServidorHome")
@Scope(ScopeType.CONVERSATION)
public class GestaoDiretoriasServidorHome {

    @In(create = true)  // Seam busca "gestaoDiretoriasServidorDAO" no contexto EVENT
    private GestaoDiretoriasServidorDAO dao;
    // Se nao existe, cria (create=true) com escopo EVENT
    // DAO recebe EntityManager da CONVERSACAO via @In
}
```

### Fluxo Tipico: XHTML -> Home -> DAO

```
1. #{home.buscarPorCpf()}
   -> Seam resolve EL
   -> Encontra "home" no contexto CONVERSATION
   -> Injeta dependencias (@In) no home
   -> Executa metodo

2. home.buscarPorCpf()
   -> Acessa this.dao (injetado pelo Seam)
   -> dao.findUsuarioLoginByCpf(cpf)

3. dao.findUsuarioLoginByCpf(cpf)
   -> Acessa this.entityManager (injetado pelo Seam, escopo CONVERSATION)
   -> entityManager.createQuery(hql).setParameter(...).getSingleResult()
   -> Hibernate executa SQL
   -> Retorna entidade MANAGED (vinculada ao EntityManager)

4. Resultado volta para o Home
   -> Home armazena em campo (estado da conversacao)
   -> XHTML renderiza via EL #{home.usuarioLogin.nome}
```

---

## 4. EntityManager - Manutencao e Ciclo de Vida

### Configuracao

```xml
<!-- components.xml -->
<persistence:managed-persistence-context
    auto-create="true"
    name="entityManager"
    persistence-unit-jndi-name="java:/${pjepersistenceunit.name}" />
```

### Ciclo de Vida

```
[Inicio da Conversacao]
    |
    v
Seam cria EntityManager (Managed Persistence Context)
    - Vinculado a conversacao
    - Flush mode: MANUAL
    - Transacao: JTA (container-managed)
    |
    v
[Request 1] EntityManager injetado nos DAOs via @In
    - Objetos carregados ficam MANAGED
    - Alteracoes em objetos managed sao DETECTADAS (dirty checking)
    - MAS nao sao gravadas (flush MANUAL)
    |
    v
[Request 2] Mesmo EntityManager (mesma conversacao)
    - Objetos do request anterior ainda estao managed
    - Novos objetos carregados se acumulam
    |
    v
[Flush explicito] dao.flush() ou em.flush()
    - Dirty checking: detecta todas as alteracoes
    - Gera SQL (INSERT/UPDATE/DELETE)
    - Envia para o banco DENTRO da transacao JTA ativa
    |
    v
[Fim da Conversacao] (timeout ou @End)
    - EntityManager fechado
    - Todos os objetos se tornam DETACHED
    - Memoria liberada (GC)
```

### Problema: EntityManager Compartilhado entre Requests

```
O EntityManager tem escopo CONVERSATION, mas os DAOs tem escopo EVENT.
Isso significa:

- DAO e criado/destruido a cada request
- Mas o EntityManager que ele usa persiste entre requests
- Objetos carregados em requests anteriores continuam managed
- Se um objeto foi alterado em outro request (por outro usuario),
  o EntityManager local nao sabe (stale data)
```

---

## 5. Flush e Commit

### Quando Ocorre Flush

| Situacao | Quem Dispara | Efeito |
|---|---|---|
| `dao.flush()` explicito | Codigo do desenvolvedor | SQL enviado ao banco |
| `genericDAO.persist(obj)` | GenericDAO (flush apos cada persist) | SQL imediato |
| `genericDAO.update(obj)` | GenericDAO (flush apos cada merge) | SQL imediato |
| `genericDAO.remove(obj)` | GenericDAO (flush apos cada remove) | SQL imediato |
| `@End(beforeRedirect=true)` | Seam ao encerrar conversacao | Flush automatico |
| NUNCA automatico | Flush mode MANUAL | Sem flush implicito |

### Quando Ocorre Commit

```
[Request HTTP inicia]
    |
    v
WildFly abre transacao JTA automaticamente (CMT)
    |
    v
[JSF Lifecycle executa]
    - Flush pode ou nao ocorrer (depende do codigo)
    - Se flush: SQL enviado ao banco (mas nao commitado)
    |
    v
[Request HTTP termina]
    |
    v
WildFly faz COMMIT da transacao JTA
    - Se houve flush: dados persistidos definitivamente
    - Se nao houve flush: nada gravado (rollback implicito)
    - Se excecao com @ApplicationException(rollback=true): ROLLBACK
```

### Diagrama Flush vs Commit

```
Request 1: busca (SELECT)
    Transacao: BEGIN -> SELECT -> COMMIT (nada gravado)

Request 2: edita campo (UPDATE_MODEL_VALUES)
    Transacao: BEGIN -> (nada) -> COMMIT (objeto dirty mas sem flush)

Request 3: salva (INVOKE_APPLICATION com flush)
    Transacao: BEGIN -> flush() -> UPDATE SQL -> COMMIT (gravado!)

Request 4: erro (excecao)
    Transacao: BEGIN -> flush() -> UPDATE SQL -> ROLLBACK (descartado!)
```

---

## 6. Transacoes

### Container-Managed Transactions (CMT)

```
WildFly gerencia transacoes JTA automaticamente:
- Cada request HTTP = 1 transacao
- BEGIN no inicio do request
- COMMIT no final (se sem erro)
- ROLLBACK se excecao nao tratada

NAO existe @TransactionAttribute nos DAOs/Services (nao sao EJBs).
A transacao e do CONTAINER (Servlet), nao do componente.
```

### @Transactional (Seam)

```java
// Usado em Services e REST endpoints para garantir transacao
@Transactional
public void reenviarMensagensComErro() {
    // Seam garante que este metodo roda dentro de uma transacao
    // Se ja existe transacao (do container), participa dela
    // Se nao existe, cria uma nova
}
```

### UserTransaction Manual (Raro)

```java
// PrevencaoServiceSynchronized - caso excepcional
UserTransaction transaction = Transaction.instance();
try {
    transaction.begin();
    // ... operacoes ...
    transaction.commit();
} catch (Exception e) {
    transaction.rollback();
}
```

---

## 7. Contexto Conversacional - Detalhamento

### Inicio de Conversacao

```java
// Automatico: Seam inicia conversacao temporaria em cada request
// Promocao para longa: @Begin no metodo ou begin-conversation no page.xml

@Begin(join=true, flushMode=FlushModeType.COMMIT)
public void init() {
    // Conversacao longa iniciada
    // join=true: se ja existe conversacao, participa dela
}
```

### Fim de Conversacao

```java
// Explicito
@End
public void cancelar() { ... }

// Por timeout (10 minutos sem request com cid)
// Por navegacao sem cid (conversacao temporaria morre)
// Por excecao com @ApplicationException(end=true)
```

### Concurrent Request Timeout

```xml
<core:manager concurrent-request-timeout="5000" />
```

Se dois requests AJAX chegam simultaneamente para a mesma conversacao:
- O primeiro executa normalmente
- O segundo ESPERA ate 5 segundos
- Se nao conseguir acesso em 5s: erro de concorrencia

---

## 8. Lazy Loading

### Como Funciona no PJe

```
1. Query retorna ProcessoTrf (apenas dados da tabela principal)
2. processoTrf.getProcessoParteList() -> LAZY
   - Se EntityManager ABERTO (conversacao ativa): executa SELECT
   - Se EntityManager FECHADO (conversacao expirada): LazyInitializationException

3. No PJe, como EntityManager vive na CONVERSACAO (10 min):
   - Lazy loading funciona durante toda a conversacao
   - LazyInitializationException e RARO (so se conversacao expirou)
   - MAS: cada acesso lazy = 1 SELECT adicional (N+1)
```

### Bytecode Enhancement (Javassist)

```
O PJe usa instrumentacao de bytecode para lazy loading de propriedades:
- ProcessoDocumento implements FieldHandled
- ProcessoTrf implements FieldHandled
- Permite lazy loading de @OneToOne e campos LOB
- Configurado via maven-antrun-plugin (fase process-classes)
```

### Mitigacoes de N+1 no PJe

```
1. hibernate.default_batch_fetch_size = 32
   -> Ao acessar 1 lazy, carrega 32 de uma vez

2. JOIN FETCH em queries especificas
   -> "from ProcessoTrf p join fetch p.processoParteList"

3. DTO Projections (SELECT new)
   -> Evita carregar entidades completas

4. @Cacheable em entidades lookup
   -> Pessoa, ProcessoParte (quando cache ativo)
```

---

## 9. Autenticacao - Fluxo Detalhado

### Login por Senha (CPF + Senha)

```
[1] Browser POST /login.seam (username=CPF, password=senha)
    |
    v
[2] Seam Filter cria FacesContext
    |
    v
[3] JSF INVOKE_APPLICATION: #{authenticator.login()}
    |
    v
[4] Authenticator.login()
    |-- Valida campos (CPF formato, senha nao vazia)
    |-- ReCaptcha (se configurado)
    |-- Identity.instance().login()
    |       |
    |       v
    |   [5] PJeIdentityStore.authenticate(login, password)
    |       |-- Busca usuario por login (UsuarioDAO)
    |       |-- BCrypt.checkpw(password, hash)
    |       |-- Se OK: retorna true
    |       |-- Se falha: registraFalhaLogon() + incrementa falhas
    |
    v
[6] Seam dispara evento EVENT_POST_AUTHENTICATE
    |
    v
[7] Authenticator.postAuthenticate(login)
    |-- Valida: usuario ativo, tem localizacao, senha nao expirada
    |-- setUsuarioLogadoSessao(usuario) -> SESSION context
    |-- selecionarLocalizacaoAtual(usuario)
    |       |-- Carrega UsuarioLocalizacao
    |       |-- Define papel ativo
    |       |-- Carrega localizacoes filhas
    |       |-- Inicializa filtros (Hibernate Filters)
    |-- Registra log de acesso
    |-- Define cookies (SSO, StickySession)
    |
    v
[8] Redirect para home.seam
```

### Manutencao do Usuario em Sessao

```java
// Authenticator.java
Contexts.getSessionContext().set("usuarioLogado", usuario);
Contexts.getSessionContext().set("usuarioLogadoLocalizacaoAtual", localizacao);
Contexts.getSessionContext().set("idLocalizacaoAtual", idLocalizacao);
Contexts.getSessionContext().set("identificadorPapelAtual", papel.getIdentificador());
Contexts.getSessionContext().set("localizacoesFilhasAtuais", localizacoesFilhas);

// Acessivel em qualquer lugar via:
@In(value="usuarioLogado", scope=ScopeType.SESSION)
private Usuario usuarioLogado;

// Ou estaticamente:
Authenticator.getUsuarioLogado();
Authenticator.getUsuarioLocalizacaoAtual();
Authenticator.getPapelAtual();
```

---

## 10. Mapa Completo do Ciclo de Vida

```
+===========================================================================+
|                        BROWSER (Cliente)                                    |
|  [1] Usuario clica botao -> POST *.seam?cid=123                           |
+====================================|======================================+
                                     | HTTP
+====================================v======================================+
|                        WILDFLY 18 (Servidor)                               |
|                                                                            |
|  +------------------------------------------------------------------+     |
|  | FILTROS (sequencial)                                              |     |
|  |  JavaMelody -> Profiler -> SeamFilter -> CORS -> Keycloak -> REST |     |
|  +-------------------------------------|----------------------------+     |
|                                        |                                   |
|  +-------------------------------------v----------------------------+     |
|  | TRANSACAO JTA (auto-begin pelo container)                         |     |
|  |                                                                    |     |
|  |  +--------------------------------------------------------------+ |     |
|  |  | SEAM FRAMEWORK                                                | |     |
|  |  |                                                                | |     |
|  |  |  [2] Restaura Conversacao (cid=123)                           | |     |
|  |  |      -> EntityManager restaurado                              | |     |
|  |  |      -> Beans CONVERSATION restaurados                        | |     |
|  |  |                                                                | |     |
|  |  |  [3] Bijection (@In/@Out)                                     | |     |
|  |  |      -> Injeta DAOs (EVENT scope, criados agora)              | |     |
|  |  |      -> DAOs recebem EntityManager (CONVERSATION)             | |     |
|  |  |                                                                | |     |
|  |  +--------------------------------------------------------------+ |     |
|  |                                                                    |     |
|  |  +--------------------------------------------------------------+ |     |
|  |  | JSF LIFECYCLE                                                  | |     |
|  |  |                                                                | |     |
|  |  |  [4] RESTORE_VIEW -> APPLY_REQUEST -> VALIDATE                | |     |
|  |  |  [5] UPDATE_MODEL -> INVOKE_APPLICATION                       | |     |
|  |  |      |                                                         | |     |
|  |  |      v                                                         | |     |
|  |  |  #{home.salvar()}                                              | |     |
|  |  |      |                                                         | |     |
|  |  |      v                                                         | |     |
|  |  |  Home -> DAO -> EntityManager -> Hibernate -> SQL              | |     |
|  |  |      |                                                         | |     |
|  |  |      v                                                         | |     |
|  |  |  dao.flush() -> INSERT/UPDATE enviado ao banco                 | |     |
|  |  |                                                                | |     |
|  |  |  [6] RENDER_RESPONSE                                          | |     |
|  |  |      -> Renderiza XHTML (lazy loading pode ocorrer aqui!)     | |     |
|  |  |      -> Serializa ViewState                                    | |     |
|  |  +--------------------------------------------------------------+ |     |
|  |                                                                    |     |
|  | COMMIT (transacao JTA auto-commit pelo container)                  |     |
|  +--------------------------------------------------------------------+     |
|                                                                            |
+===========================================================================+
                                     | HTTP Response
+====================================v======================================+
|                        BROWSER (Cliente)                                    |
|  [7] Recebe HTML/AJAX parcial -> Atualiza DOM                             |
+===========================================================================+
```

---

## 11. Riscos Arquiteturais

### Criticos

| # | Risco | Descricao | Impacto |
|---|---|---|---|
| 1 | **EntityManager em conversacao longa** | Objetos acumulam por ate 10 minutos | Memory leak progressivo |
| 2 | **Flush MANUAL sem disciplina** | Desenvolvedor pode esquecer flush() | Dados perdidos silenciosamente |
| 3 | **GenericDAO flush apos cada operacao** | Anula batch insert (batch_size=200 inutil) | Performance degradada |
| 4 | **Dirty checking em centenas de objetos** | A cada flush, Hibernate compara TODOS os managed | CPU spike |
| 5 | **Lazy loading na fase RENDER_RESPONSE** | SELECT durante renderizacao = N+1 imprevisivel | Latencia variavel |

### Altos

| # | Risco | Descricao | Impacto |
|---|---|---|---|
| 6 | **Concurrent request timeout (5s)** | AJAX simultaneo bloqueia | UX degradada |
| 7 | **ViewState server-side (max 4)** | Navegacao rapida = ViewExpiredException | Erro para usuario |
| 8 | **25 componentes SESSION** | Cada sessao consome memoria significativa | Escalabilidade limitada |
| 9 | **Conversacao nao encerrada** | Se @End nao e chamado, vive 10 min | Memoria desperdicada |
| 10 | **Stale data entre requests** | Objeto managed pode estar desatualizado | Dados inconsistentes |

---

## 12. Pontos Criticos de Memoria

### Por Sessao de Usuario

```
Memoria estimada por sessao:
+------------------------------------------+
| Componente                    | Estimado |
+------------------------------------------+
| 25 beans SESSION              | ~2 MB    |
| 5 beans @Startup              | ~1 MB    |
| EntityManager (conversacao)   | ~5-20 MB |
| ViewState (4 views)           | ~2 MB    |
| Objetos managed acumulados    | ~5-50 MB |
| HttpSession overhead          | ~1 MB    |
+------------------------------------------+
| TOTAL POR USUARIO             | ~16-76 MB|
+------------------------------------------+

Com 100 usuarios simultaneos: 1.6 - 7.6 GB apenas em sessoes
Com 500 usuarios simultaneos: 8 - 38 GB (inviavel sem tuning)
```

### Pontos de Acumulo

```
1. EntityManager (CONVERSATION)
   - Cada query adiciona objetos managed
   - Nunca faz clear() automaticamente
   - Vive 10 minutos

2. ProcessoTrf (God Entity)
   - 20+ colecoes lazy
   - Cada acesso carrega mais dados
   - Referencia circular com ProcessoParte

3. Arvores hierarquicas (SESSION)
   - AssuntoTrf, ClasseJudicial, TipoPessoa
   - Carregadas inteiras com JOIN FETCH
   - Ficam na sessao ate logout

4. Suggest beans (SESSION)
   - Resultados de busca acumulam
   - Sem limite de tamanho
```

---

## 13. Problemas de Concorrencia

### Concurrent Request na Mesma Conversacao

```
Cenario: Usuario clica rapido em 2 botoes AJAX

Request A: chega primeiro, adquire lock da conversacao
Request B: chega 100ms depois, ESPERA (concurrent-request-timeout=5000ms)

Se Request A demora > 5s:
    Request B recebe erro de timeout
    Usuario ve mensagem de erro ou comportamento inesperado

Mitigacao no PJe: ajaxQueue.xhtml (fila de requests AJAX)
```

### Stale Data (Leitura Suja)

```
Cenario: 2 usuarios editam o mesmo processo

Usuario A: carrega ProcessoTrf (versao 1) na conversacao
Usuario B: carrega ProcessoTrf (versao 1) na conversacao
Usuario A: altera e faz flush() -> banco tem versao 2
Usuario B: altera e faz flush() -> SOBRESCREVE com base na versao 1!

Problema: Nao ha optimistic locking (@Version) nas entidades principais
Resultado: Last-write-wins (perda de dados silenciosa)
```

### Lock de Banco (Transacao Longa)

```
Cenario: flush() seguido de operacao demorada antes do commit

Request: BEGIN -> flush() (row locked) -> operacao lenta -> COMMIT

Durante a operacao lenta, a row esta locked no banco.
Outros requests que tentam UPDATE na mesma row ficam bloqueados.
Se timeout do banco: deadlock ou lock timeout exception.
```

---

## 14. Gargalos Transacionais

### Flush Prematuro no GenericDAO

```java
// GenericDAO.java - PROBLEMA
public <T> T persist(T object) {
    entityManager.persist(object);
    entityManager.flush();  // FLUSH IMEDIATO!
    return object;
}

// Consequencia:
// - Cada persist = 1 flush = 1 roundtrip ao banco
// - batch_size=200 configurado mas NUNCA usado
// - 10 inserts = 10 flushes = 10 roundtrips
// - Deveria ser: 10 persists + 1 flush = 1 roundtrip (batch)
```

### Sequence sem Pool (allocationSize=-1)

```
Cada INSERT precisa de um ID:
1. SELECT nextval('sq_tb_processo') -> roundtrip ao banco
2. INSERT INTO tb_processo (id=valor) -> roundtrip ao banco

Total: 2 roundtrips por INSERT
Com allocationSize=50: 1 roundtrip a cada 50 INSERTs
```

### Hibernate Filters (Seguranca Row-Level)

```
Cada query em ProcessoTrf pode ter ate 10 subqueries adicionais:

SELECT * FROM tb_processo_trf pt
WHERE pt.id_orgao_julgador = ?
  AND EXISTS (subquery filtro advogado)
  AND EXISTS (subquery filtro segredo justica)
  AND EXISTS (subquery filtro localizacao)
  -- ... mais 7 filtros

Impacto: queries simples se tornam complexas
Mitigacao: filtros sao ativados seletivamente por perfil
```

### Heranca JOINED em Pessoa (4 JOINs)

```sql
-- Qualquer query que envolve Pessoa:
SELECT * FROM tb_pessoa p
JOIN tb_usuario u ON p.id_pessoa = u.id_usuario
JOIN tb_usuario_login ul ON u.id_usuario = ul.id_usuario
LEFT JOIN tb_pessoa_fisica pf ON p.id_pessoa = pf.id_pessoa_fisica

-- 4 tabelas em JOIN para carregar 1 pessoa
-- Em listagens com 50 pessoas: 4 JOINs x 50 = overhead significativo
```

---

## 15. Resumo: Fluxo Critico de Performance

```
[Pior Caso - Listagem de Processos]

1. Request chega -> Transacao JTA aberta
2. Seam restaura conversacao (EntityManager com objetos de requests anteriores)
3. JSF INVOKE_APPLICATION: #{processoList.getResultList()}
4. DAO executa query:
   - JPQL com 10 Hibernate Filters (subqueries de seguranca)
   - JOIN com tb_processo (heranca JOINED)
   - Retorna 20 ProcessoTrf
5. Para cada ProcessoTrf, RENDER_RESPONSE acessa:
   - processoTrf.getProcessoParteList() -> LAZY -> SELECT (N+1)
   - processoParte.getPessoa() -> EAGER -> ja carregado (mas com 4 JOINs)
   - processoTrf.getClasseJudicial() -> LAZY -> SELECT
6. Total de queries: 1 (principal) + 20 (partes) + 20 (classes) = 41 queries
7. Todos os objetos ficam MANAGED no EntityManager (ate 10 min)
8. Transacao JTA commit (sem flush, apenas SELECTs)

Tempo estimado: 500ms - 3s dependendo do volume de dados
```
