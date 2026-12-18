---
inclusion: fileMatch
fileMatchPattern: ['**/*Home.java', '**/*Action.java', '**/components.xml', '**/pages.xml']
---
# JBoss Seam 2 no PJe - Documentacao Tecnica Completa

## Visao Geral

O JBoss Seam 2.2.2.Final e o framework central do PJe. Ele atua como:
- Container IoC (substitui CDI/Spring)
- Gerenciador de conversacoes (Extended Persistence Context)
- Integrador JSF + JPA + jBPM + Security
- Framework de componentes (Home, EntityQuery, Events)

Toda a aplicacao depende do Seam. Nao ha como migrar incrementalmente.

---

## 1. Home Classes (Padrao CRUD)

### Hierarquia

```
org.jboss.seam.framework.EntityHome<T> (Seam built-in)
    |
    v
br.com.itx.component.AbstractHome<T> (Base customizada do PJe)
    |   - persist() com before/after hooks
    |   - update() com before/after hooks
    |   - remove() com evento afterRemove
    |   - newInstance() com clearForm()
    |   - inactive() para soft delete
    |   - lockedFields (campos que nao limpam no newInstance)
    |   - tab management (search/form)
    |   - reportMessage() para FacesMessages
    |   - gerarRelatorioEmPdf()
    |
    v
Homes concretos (~100+ classes)
    - GestaoDiretoriasServidorHome
    - ProcessoTrfHome
    - PessoaAdvogadoHome
    - UsuarioLocalizacaoHome
    - etc.
```

### Padrao de Uso

```java
@Name("gestaoDiretoriasServidorHome")
@Scope(ScopeType.CONVERSATION)
public class GestaoDiretoriasServidorHome implements Serializable {

    @In(create = true)
    private GestaoDiretoriasServidorDAO dao;

    // Estado da conversacao
    private String cpf;
    private UsuarioLogin usuarioLogin;

    // Acoes
    public void buscarPorCpf() { ... }
    public void salvar() { dao.persist(entity); dao.flush(); }
    public void remover(Entity e) { dao.remove(e); dao.flush(); }
}
```

### AbstractHome - Ciclo de Vida

```
[XHTML] #{home.persist()}
    |
    v
AbstractHome.persist()
    |-- beforePersistOrUpdate() -> validacoes customizadas
    |-- super.persist() -> EntityHome.persist()
    |       |-- getEntityManager().persist(instance)
    |       |-- getEntityManager().flush()
    |       |-- joinTransaction()
    |-- updateOldInstance() -> clona para comparacao
    |-- afterPersistOrUpdate(ret) -> pos-processamento
    |-- raiseEvent("afterPersist") -> notifica observers
    |
    v
[Se erro]
    |-- EntityExistsException -> "Registro ja cadastrado"
    |-- ConstraintViolationException -> "Registro ja cadastrado"
    |-- cloneEntity(instance) -> preserva dados sem ID
```

### Diferenca: Home vs Home Customizado

| Aspecto | AbstractHome (EntityHome) | Home Customizado (Serializable) |
|---|---|---|
| Heranca | extends EntityHome<T> | implements Serializable |
| EntityManager | Herdado do EntityHome | Nao tem (usa DAO) |
| persist/update | Metodos built-in | Metodos manuais |
| Escopo | CONVERSATION | CONVERSATION |
| Uso | CRUDs padrao | Telas complexas |
| Exemplo | UsuarioLoginHome | GestaoDiretoriasServidorHome |

---

## 2. EntityQuery (Listagens)

### Hierarquia

```
org.jboss.seam.framework.EntityQuery<E> (Seam built-in)
    |
    +-- br.com.infox.DAO.EntityList<E> (Padrao)
    |       - SearchField com criterios
    |       - Paginacao (page/maxResults)
    |       - Pesquisa salva (Pesquisa entity)
    |       - Ordenacao customizavel
    |       - getResultList() com restrictions
    |
    +-- br.com.infox.DAO.EntityListBeta<E> (Otimizado)
    |       - Evita refresh() desnecessario
    |       - Cache de restrictions (valueExpressionList)
    |       - Menos roundtrips ao banco
    |
    +-- br.com.itx.component.grid.GridQuery (UI Grid)
            - Colunas visiveis/ocultas
            - SearchFields com UI
            - Integracao com Home
            - Escopo CONVERSATION
```

### Padrao de Uso (EntityList)

```java
@Name("processoList")
public class ProcessoList extends EntityList<ProcessoTrf> {

    @Override
    protected String getDefaultEjbql() {
        return "select o from ProcessoTrf o";
    }

    @Override
    protected String getDefaultOrder() {
        return "o.dataAutuacao desc";
    }

    @Override
    protected void addSearchFields() {
        addSearchField("numeroProcesso", SearchCriteria.igual);
        addSearchField("classeJudicial", SearchCriteria.igual);
    }
}
```

### EntityListBeta - Otimizacao

```java
// Comentario no codigo:
// "Classe em teste para substituir a EntityList. Essa nova classe tenta evitar
//  que seja feita consultas desnecessarias ao banco de dados, basicamente isso
//  e feito evitando chamadas ao refresh do EntityQuery, o qual limpa caches de
//  consulta providos pelo Seam em nivel de contexto Conversation."

// Diferenca chave:
public void setRestrictions() {
    if (valueExpressionList != null) {
        return; // JA CALCULOU, nao recalcula!
    }
    // ... monta restrictions apenas 1 vez
}
```

---

## 3. Bijection (@In / @Out)

### @In (Injecao)

```java
// Injecao com criacao automatica
@In(create = true)
private GestaoDiretoriasServidorDAO dao;
// Seam busca "gestaoDiretoriasServidorDAO" no contexto
// Se nao existe, cria com @Name e escopo definido na classe

// Injecao de sessao
@In(value="usuarioLogado", scope=ScopeType.SESSION, required=false)
private Usuario usuarioLogado;

// Injecao obrigatoria
@In
protected EntityManager entityManager;
// Se nao encontrar, lanca excecao

// Injecao com nome explicito
@In(value="pje:cadastro:inscricaoMF", scope=ScopeType.SESSION)
private String inscricaoMF;
```

### @Out (Outjecao) - Pouco Usado no PJe

```java
// Raro no PJe - preferem Contexts.set() direto
@Out(scope=ScopeType.SESSION)
private Usuario usuarioLogado;
```

### Contextos Diretos (Alternativa ao @Out)

```java
// Padrao mais usado no PJe para expor valores:
Contexts.getSessionContext().set("usuarioLogado", usuario);
Contexts.getSessionContext().set("idLocalizacaoAtual", id);
Contexts.getConversationContext().set(componentName, entity);
Contexts.getEventContext().set("cadastrante", pessoa);
```

### @BypassInterceptors

```java
// Desabilita bijection para performance
@Name("skinZoom")
@Scope(ScopeType.SESSION)
@BypassInterceptors  // Nao faz @In/@Out a cada request
public class SkinZoom extends Selector { ... }
```

Usado em ~25 componentes SESSION para evitar overhead de bijection.

---

## 4. Conversacoes

### Configuracao

```xml
<!-- components.xml -->
<core:manager
    concurrent-request-timeout="5000"
    conversation-id-parameter="cid"
    conversation-timeout="600000"
    default-flush-mode="MANUAL"
    parent-conversation-id-parameter="pid" />
```

### Inicio de Conversacao

```java
// Via anotacao
@Begin(join=true, flushMode=FlushModeType.MANUAL)
public void init() { ... }

// Via pages.xml
<page view-id="/login.xhtml">
    <begin-conversation join="true"/>
</page>

// Automatico: Seam cria conversacao temporaria em cada request
```

### Fim de Conversacao

```java
// Via anotacao
@End
public void cancelar() { ... }

@End(beforeRedirect=true)
public void finalizar() { ... }

// Via pages.xml
<navigation>
    <rule if-outcome="painel">
        <end-conversation/>
        <redirect view-id="/Painel/painel_usuario/list.seam"/>
    </rule>
</navigation>

// Via excecao
<exception class="javax.persistence.OptimisticLockException">
    <end-conversation/>
    <redirect view-id="/error.xhtml"/>
</exception>
```

### Propagacao do EntityManager

```
Conversacao LONGA (cid=123):
    Request 1: EntityManager criado, vinculado a conversacao
    Request 2: Mesmo EntityManager (cid=123 no form/URL)
    Request 3: Mesmo EntityManager
    ...
    Timeout/End: EntityManager fechado

Conversacao TEMPORARIA (sem cid):
    Request: EntityManager criado e destruido no mesmo request
```

---

## 5. Interceptadores

### Cadeia de Interceptadores Seam (ordem)

```
[1] ExceptionInterceptor (around TransactionInterceptor)
[2] CustomJbpmTransactionalInterceptor (around Rollback, BPM, Conversation, Bijection)
[3] RollbackInterceptor
[4] BusinessProcessInterceptor (jBPM)
[5] ConversationInterceptor
[6] BijectionInterceptor (@In/@Out)
[7] PJeDAOInterceptor (nos DAOs)
[8] IgnoreFacesTransactionMessageInterceptor
```

### CustomJbpmTransactionalInterceptor

```java
// Gerencia transacoes no contexto jBPM
@Interceptor(stateless = false,
    around = {RollbackInterceptor.class, BusinessProcessInterceptor.class,
              ConversationInterceptor.class, BijectionInterceptor.class})
public class CustomJbpmTransactionalInterceptor {

    @AroundInvoke
    public Object aroundInvoke(InvocationContext invocation) throws Exception {
        if (!gerenciarTransacao(invocation)) {
            return invocation.proceed();
        }
        return new CustomTransactionalWork<Object>(true) {
            protected Object work() throws Exception {
                return invocation.proceed();
            }
        }.workInTransaction();
    }
}
```

### PJeDAOIntercepted

```java
// Anotacao nos DAOs para interceptacao
@PJeDAOIntercepted
@Scope(ScopeType.EVENT)
public abstract class BaseDAO<E> implements Serializable { ... }
```

---

## 6. pages.xml (Navegacao e Seguranca)

### Estrutura Global (WEB-INF/pages.xml)

```xml
<pages no-conversation-view-id="/home.xhtml"
       login-view-id="/login.xhtml">

    <!-- Navegacao global -->
    <page view-id="*">
        <navigation>
            <rule if-outcome="home"><redirect view-id="/home.xhtml"/></rule>
            <rule if-outcome="painel">
                <end-conversation/>
                <redirect view-id="/Painel/painel_usuario/list.seam"/>
            </rule>
        </navigation>
    </page>

    <!-- Seguranca por diretorio -->
    <page view-id="/pages/*" login-required="true"/>
    <page view-id="/pages/admin/*">
        <restrict>#{s:hasRole('admin')}</restrict>
    </page>

    <!-- Acoes de pagina -->
    <page view-id="/login.xhtml" action="#{authenticator.authenticateSSO}">
        <begin-conversation join="true"/>
    </page>

    <!-- Tratamento de excecoes -->
    <exception class="javax.faces.application.ViewExpiredException">
        <redirect view-id="#{not identity.loggedIn? '/login.xhtml': '/error.xhtml'}"/>
    </exception>
</pages>
```

### pages.xml Individuais (por tela)

```xml
<!-- useradmin/usuarioListView.page.xml -->
<page login-required="true">
    <restrict>#{security.checkPage()}</restrict>
    <action execute="#{userSearch.loadUsers}"/>
    <param name="id" value="#{usuarioLoginHome.usuarioId}"/>
    <param name="tab" value="#{usuarioLoginHome.tab}"/>
    <action if="#{usuarioLoginHome.tab == 'search'}" execute="#{componenteHome.newInstance()}"/>
</page>
```

---

## 7. components.xml

### Componentes Registrados

```xml
<!-- Persistence Contexts -->
<persistence:managed-persistence-context auto-create="true" name="entityManager" .../>
<persistence:managed-persistence-context auto-create="true" name="entityManagerLog" .../>

<!-- Async -->
<async:quartz-dispatcher />

<!-- BPM -->
<bpm:jbpm />

<!-- Security -->
<security:remember-me enabled="false" mode="disabled" />

<!-- Mail -->
<mail:mail-session host="..." port="..." />

<!-- REST -->
<resteasy:application resource-path-prefix="/rest" scan-resources="true" />

<!-- Factories -->
<factory name="versao" scope="application" value="${project.version}" />
<factory name="mimeData" scope="application" value="..." />

<!-- Componentes customizados -->
<component class="br.com.itx.component.Util" name="util" />
<component class="br.jus.pje.nucleo.util.StringUtil" name="stringUtil" />
<!-- + 10 classes Apache Commons registradas como componentes Seam -->

<!-- Mocks condicionais -->
<component name="consultaClienteReceitaPFCNJ"
    class="...ConsultaClienteReceitaPFMock"
    precedence="100" installed="${pje.mockReceita}"/>
```

---

## 8. Seguranca Seam

### Identity e Roles

```java
// Verificacao programatica
Identity.instance().isLoggedIn();
Identity.instance().hasRole("MAGISTRADO");

// EL em XHTML
#{identity.loggedIn}
#{s:hasRole('admin')}
#{s:hasPermission('seam.user', 'update')}

// pages.xml
<restrict>#{security.checkPage()}</restrict>

// @Restrict em classes
@Restrict("#{identity.loggedIn}")
public class FluxoServiceImpl { ... }

@Restrict("#{identity.loggedIn and s:hasRole('pje:criminal:admin')}")
public class CriminalRestController { ... }
```

### PJeIdentityStore

```java
@Name("org.jboss.seam.security.identityStore")
@Scope(ScopeType.SESSION)
public class PJeIdentityStore implements IdentityStore {
    // Substitui o IdentityStore padrao do Seam
    // Delega para banco local ou Keycloak
    // Gerencia roles via Papel entity
}
```

---

## 9. @Factory

### Padroes Encontrados

```java
// APPLICATION scope - constantes
@Factory(scope=ScopeType.APPLICATION, value="producao")
public String getProducao() { return "false"; }

// SESSION scope - dados do usuario
@Factory(autoCreate=true, value="sessao.textoAssinatura", scope=ScopeType.SESSION)
public String getTextoAssinatura() {
    return RandomStringUtils.random(32, ...);
}

// EVENT scope - valores computados por request
// Definidos em components.xml:
<factory name="eventsTreeEventoBeanSelectedFactory" scope="EVENT"
    value="#{eventsTree.selectedEventoBean}" />
```

---

## 10. Eventos (@Observer / Events.instance().raiseEvent)

### Eventos de Ciclo de Vida

```java
// Pos-autenticacao
@Observer(Identity.EVENT_POST_AUTHENTICATE)
public void postAuthenticate() { ... }

// Login bem-sucedido
@Observer(Identity.EVENT_LOGIN_SUCCESSFUL)
public void onLoginSuccessful() { ... }

// Inicializacao da aplicacao
@Observer("org.jboss.seam.postInitialization")
public void onStartup() { ... }
```

### Eventos de Dominio

```java
// Disparo
Events.instance().raiseEvent("REDISTRIBUIR_PROCESSO", processoTrf);
Events.instance().raiseEvent(Eventos.EVENTO_LOGIN_SSO_REGISTRAR, parametroVo);
Events.instance().raiseEvent(IgnoreFacesTransactionMessageEvent.IGNORE_MESSAGE);

// Observacao
@Observer("REDISTRIBUIR_PROCESSO")
public void redistribuir(ProcessoTrf processo) { ... }

@Observer(Eventos.EVENTO_LOGIN_SSO_REGISTRAR)
public void registraLogonSSO(ParametroEventoRegistroLoginVO vo) { ... }
```

---

## 11. Memory Leaks e Riscos

### Conversacoes Acumuladas

```
Problema: Se usuario abre multiplas abas, cada aba cria uma conversacao.
Cada conversacao tem seu EntityManager com objetos managed.

Cenario:
- Usuario abre 5 abas de processos diferentes
- Cada aba = 1 conversacao = 1 EntityManager
- Cada EntityManager acumula objetos por 10 minutos
- 5 conversacoes x 20MB = 100MB por usuario

Mitigacao existente: conversation-timeout=600000 (10 min)
Mitigacao ausente: limite de conversacoes por sessao
```

### Componentes SESSION com @Startup

```
5 componentes carregam dados do banco na criacao da sessao:
- ModeloDocumentoAction (@Startup)
- RegistraEventoAction (@Startup)
- VerificaEventoAction (@Startup)
- SelectTemplateAction (@Startup)
- TipoProcessoDocumentoAction (@Startup)

Impacto: 5 queries ao banco para CADA novo login
Risco: Se queries forem lentas, login fica lento
```

### EntityList sem Limite

```java
// EntityList.getResultList() pode retornar TODOS os registros
public List<E> list() {
    setMaxResults(null);  // SEM LIMITE!
    return getResultList();
}

// Se chamado sem filtro em tabela grande: OutOfMemoryError
```

### AbstractHome.isManaged() - Re-fetch Silencioso

```java
@Override
public boolean isManaged() {
    if (getInstance() != null && isIdDefined() && !super.isManaged()) {
        // Se objeto nao esta mais managed, faz find() silenciosamente!
        setInstance(getEntityManager().find(getEntityClass(), getId()));
    }
    return super.isManaged();
}
// Risco: pode fazer SELECT inesperado durante renderizacao
```

---

## 12. Acoplamentos Criticos

### Seam em TODAS as Camadas

```
View (XHTML):  #{home.metodo()} -> resolve via Seam EL
Controller:    @Name, @Scope, @In, @Out, @Begin, @End
Service:       @Name, @Scope, @In, @Transactional, @Observer
DAO:           @Name, @Scope, @In (EntityManager), @PJeDAOIntercepted
Entidade:      Sem Seam (unica camada limpa)
```

### ComponentUtil.getComponent() - Service Locator

```java
// Anti-pattern usado em ~200+ locais
ProcessoTrfHome home = ComponentUtil.getComponent("processoTrfHome");
UsuarioManager manager = ComponentUtil.getComponent(UsuarioManager.class);

// Problema: dependencia invisivel (nao aparece em @In)
// Impossivel de mockar em testes unitarios
// Cria acoplamento implicito entre componentes
```

### Contexts.set() Direto

```java
// ~50+ variaveis de sessao setadas diretamente
Contexts.getSessionContext().set("usuarioLogado", usuario);
Contexts.getSessionContext().set("idLocalizacaoAtual", id);
Contexts.getSessionContext().set("identificadorPapelAtual", papel);

// Problema: nao ha tipagem, nao ha validacao
// Qualquer classe pode ler/escrever qualquer variavel
// Nao ha contrato definido
```

---

## 13. Resumo de Componentes por Escopo

| Escopo | Qtd Estimada | Exemplos | Risco |
|---|---|---|---|
| EVENT | ~300+ | DAOs, Services, Managers | Baixo (stateless) |
| CONVERSATION | ~100+ | Homes, EntityLists, GridQuery | Medio (acumula estado) |
| SESSION | ~25 | Menu, Skin, Suggest, Auth vars | Alto (memoria por usuario) |
| APPLICATION | ~15 | AMQP, Pesquisa, Mime, Factories | Baixo (singleton) |

---

## 14. Pontos de Atencao para Desenvolvimento

### Regras que TODO desenvolvedor deve saber:

1. **Flush e MANUAL** - Voce DEVE chamar `flush()` para gravar dados
2. **EntityManager vive na conversacao** - Objetos ficam managed entre requests
3. **@In(create=true)** - Se o componente nao existe, sera criado
4. **Conversacao morre em 10 min** - Nao confie em estado apos inatividade
5. **@BypassInterceptors** - Desabilita @In/@Out (use com cuidado)
6. **ComponentUtil.getComponent()** - Evite, prefira @In
7. **newInstance()** - Nao faz detach do objeto anterior (fica managed)
8. **EntityList sem filtro** - Pode carregar tabela inteira na memoria
9. **@Observer** - Executa sincronamente no mesmo request
10. **Concurrent requests** - Timeout de 5s para mesma conversacao
