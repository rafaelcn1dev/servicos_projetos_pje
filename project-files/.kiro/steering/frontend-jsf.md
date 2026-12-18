---
inclusion: fileMatch
fileMatchPattern: ['**/*.xhtml', '**/*.page.xml', '**/faces-config.xml']
---
# Análise Frontend JSF - PJe (v2.11.1.0)

## Versões e Frameworks de UI

| Tecnologia | Versão | Função |
|---|---|---|
| **JSF** | 1.2 (Mojarra 1.2_15) | Spec de componentes server-side |
| **Facelets** | 1.1.15 | View handler / templating |
| **RichFaces** | 3.3.4.Final | Componentes ricos + Ajax (a4j) |
| **JBoss Seam** | 2.2.2.Final | Integração JSF + conversações |
| **Angular 2+** | (versão não identificada) | SPA em iframe para módulos novos |
| **jQuery** | (bundled) | Manipulação DOM auxiliar |
| **CKEditor** | (integrado) | Editor de texto rico |

### NÃO utiliza:
- ❌ PrimeFaces
- ❌ OmniFaces
- ❌ ICEfaces
- ❌ BootsFaces
- ❌ JSF 2.x

### Biblioteca de Componentes Customizada

O projeto possui uma **biblioteca de componentes própria** (namespace `http://www.itx.com.br/jsf`, prefixo `wi:`) com **100+ tags customizadas** distribuídas em 7 taglibs:

| Taglib | Arquivo | Quantidade | Conteúdo |
|---|---|---|---|
| `itx.core.form` | itx.core.form.taglib.xml | ~60 tags | Campos de formulário (inputText, selectOneMenu, etc.) |
| `itx.core.grid` | itx.core.grid.taglib.xml | ~25 tags | DataTables, colunas, toolbars |
| `itx.core.generic` | itx.core.generic.taglib.xml | ~15 tags | Modal, drag-drop, mask, links |
| `itx.core.report` | itx.core.report.taglib.xml | — | Relatórios |
| `itx.bpm.form` | itx.bpm.form.taglib.xml | — | Formulários BPM |
| `infox.pje.form` | infox.pje.form.taglib.xml | ~12 tags | Campos PJe específicos (CPF, OAB, processo) |
| `pje` | pje.taglib.xml | ~30 tags | Componentes de domínio (assinatura, editor, autos) |

---

## Escopos Utilizados

### Distribuição de Escopos (Seam)

| Escopo | Quantidade | Uso Principal |
|---|---|---|
| **EVENT** | ~300+ componentes | DAOs, Services, Managers (stateless por request) |
| **CONVERSATION** | ~100+ componentes | Homes, Actions (CRUD com estado) |
| **SESSION** | ~25 componentes | Menu, Skin, Suggest beans, Actions de workflow |
| **APPLICATION** | ~15 componentes | Services singleton (AMQP, Pesquisa, Mime) |
| **PAGE** | Raro | Casos específicos |

### Componentes SESSION (Potencialmente Perigosos)

| Componente | Classe | Risco |
|---|---|---|
| `Menu` | br.com.infox.access.Menu | Estrutura de menu na sessão |
| `modeloDocumento` | ModeloDocumentoAction | @Startup - carrega na criação da sessão |
| `registraEventoAction` | RegistraEventoAction | @Startup - carrega na criação da sessão |
| `verificaEventoAction` | VerificaEventoAction | @Startup - carrega na criação da sessão |
| `selectTemplate` | SelectTemplateAction | @Startup - carrega na criação da sessão |
| `tipoDocumento` | TipoProcessoDocumentoAction | @Startup - carrega na criação da sessão |
| `skinZoom` | SkinZoom | Preferência visual |
| `wiSkin` | Skin | Preferência visual |
| `intervaloPainel` | IntervaloSelector | Configuração de painel |
| `logAcessoBean` | LogAcessoBean | Log de acesso |
| `pessoaSuggest` | PessoaSuggestBean | Cache de sugestões |
| `papelSuggest` | PapelSuggestBean | Cache de sugestões |
| `tipoPessoaSuggest` | TipoPessoaSuggestBean | Cache de sugestões |
| `actionTemplateHandler` | ActionTemplateHandler | Templates de ação |
| `registraEstatistica` | RegistraEstatistica | Estatísticas |

**Impacto:** Cada sessão de usuário carrega ~25 objetos na memória do servidor, incluindo 5 com `@Startup` que inicializam imediatamente.

---

## Padrões de Bean

### Padrão Home (CRUD Principal)

```java
@Name("gestaoDiretoriasServidorHome")
@Scope(ScopeType.CONVERSATION)
public class GestaoDiretoriasServidorHome implements Serializable {
    @In(create = true)
    private GestaoDiretoriasServidorDAO gestaoDiretoriasServidorDAO;
    
    // Estado da tela
    private String cpf;
    private UsuarioLogin usuarioLogin;
    private List<GestaoDiretoriasServidor> gruposVinculados;
    
    // Ações
    public void buscarPorCpf() { ... }
    public void salvar() { ... }
    public void remover(GestaoDiretoriasServidor entity) { ... }
}
```

### Padrão Action (Ações Pontuais)

```java
@Name("consultaExpedienteAction")
@Scope(ScopeType.CONVERSATION)
public class ConsultaExpedienteAction implements Serializable {
    // Ações específicas de uma funcionalidade
}
```

### Padrão List (Listagens com Paginação)

```java
// Herda de EntityQuery do Seam
@Name("processoList")
public class ProcessoList extends EntityQuery<ProcessoTrf> {
    // Paginação automática via Seam
}
```

---

## Fluxo AJAX

### Componentes Ajax Utilizados

| Componente | Namespace | Função |
|---|---|---|
| `a:commandButton` | richfaces.org/a4j | Botão com submit AJAX |
| `a:commandLink` | richfaces.org/a4j | Link com submit AJAX |
| `a:support` | richfaces.org/a4j | Evento AJAX em qualquer componente |
| `a:jsFunction` | richfaces.org/a4j | Função JS que dispara AJAX |
| `a:outputPanel` | richfaces.org/a4j | Container para reRender |
| `a:region` | richfaces.org/a4j | Delimita região de processamento |
| `a:form` | richfaces.org/a4j | Form com suporte AJAX |
| `a:loadScript` | richfaces.org/a4j | Carregamento de JS |
| `rich:tabPanel` | richfaces.org/rich | Abas com switchType="ajax" |
| `rich:dataTable` | richfaces.org/rich | Tabela de dados |
| `rich:modalPanel` | richfaces.org/rich | Modal |
| `rich:suggestionbox` | richfaces.org/rich | Autocomplete |
| `rich:tree` | richfaces.org/rich | Árvore hierárquica |

### Padrão AJAX Típico

```xml
<!-- Botão AJAX com reRender parcial -->
<a:commandButton id="btnBuscar"
    value="Buscar"
    action="#{gestaoDiretoriasServidorHome.buscarPorCpf()}"
    reRender="painelDadosUsuario, painelGruposVinculados"
    onclick="showLoading();"
    oncomplete="hideLoading();"/>

<!-- Região para processamento parcial -->
<a:region renderRegionOnly="true">
    <s:div id="searchGridRegion">
        <ui:insert name="searchGrid"/>
    </s:div>
</a:region>
```

### Ajax Queue (Controle de Concorrência)

```xml
<!-- Incluído em todos os templates -->
<ui:include src="ajaxQueue.xhtml" />
```

Configuração no components.xml:
```xml
<core:manager concurrent-request-timeout="${concurrent_request_timeout}" />
<!-- concurrent_request_timeout = 5000ms (default) -->
```

---

## Templates

### Hierarquia de Templates

```
WEB-INF/xhtml/templates/
├── template.xhtml              ← Base (header + sidebar + body)
├── tabbedTemplate.xhtml        ← CRUD padrão (search tab + form tab)
├── templateAbas.xhtml          ← Variante com abas customizáveis
├── templateNovoPainel.xhtml    ← Layout com painel novo
├── simpleTemplateNg.xhtml      ← Para páginas Angular (iframe)
├── cssTopo.xhtml               ← CSS global
├── jsTopo.xhtml                ← JS global
├── header.xhtml                ← Cabeçalho
├── sidebar.xhtml               ← Menu lateral
└── ajaxQueue.xhtml             ← Fila AJAX
```

### Template Principal (tabbedTemplate.xhtml)

```xml
<rich:tabPanel switchType="ajax" selectedTab="#{home.tab}">
    <rich:tab id="search" label="Pesquisa" action="#{home.onClickSearchTab}">
        <a:region renderRegionOnly="#{renderRegionOnlySearchGrid}">
            <ui:insert name="searchGrid"/>
        </a:region>
    </rich:tab>
    <rich:tab id="form" label="Formulário" rendered="#{home.managed or canEdit}">
        <a:region renderRegionOnly="true">
            <ui:insert name="form"/>
        </a:region>
    </rich:tab>
    <ui:insert name="tabs" />  <!-- Abas extras -->
</rich:tabPanel>
```

### Uso nas Páginas

```xml
<ui:composition template="/WEB-INF/xhtml/templates/tabbedTemplate.xhtml">
    <ui:define name="title">Gestão de Diretorias</ui:define>
    <ui:define name="searchGrid">...</ui:define>
    <ui:define name="form">...</ui:define>
</ui:composition>
```

---

## Integração Angular (Frontend Moderno)

### Arquitetura Híbrida JSF + Angular

```
┌─────────────────────────────────────────┐
│ Página JSF (sessao.xhtml)               │
│                                          │
│  ┌────────────────────────────────────┐ │
│  │ <iframe id="ngFrame">              │ │
│  │   Angular SPA (PJe 2.0 Client)    │ │
│  │   URL: pje2UrlCliente + hash       │ │
│  └────────────────────────────────────┘ │
│                                          │
│  Comunicação: window.postMessage()       │
│  Payload: PJe.CONSTANTES (sessão, etc.) │
└─────────────────────────────────────────┘
```

### Módulos Angular Identificados

| Diretório | Funcionalidade |
|---|---|
| `ng2/sessao.xhtml` | Sessão de Julgamento |
| `ng2/pje-frame.xhtml` | Redirect bridge para Angular |
| `ng/` | AngularJS legado |

### Comunicação JSF ↔ Angular

```javascript
// JSF envia constantes para Angular via postMessage
PJe.CONSTANTES = {
    CODIGO_SEGURANCA: '#{pjeUtil.pjeOfficeCodigoSeguranca}',
    WEB_ROOT: '#{pjeUtil.webRoot}',
    TIPO_JUSTICA: '#{parametroUtil.tipoJustica}',
    JSESSIONID: PJe.getCookie("JSESSIONID"),
    ID_USUARIO_LOCALIZACAO: '#{authenticator.getUsuarioLocalizacaoAtual().idUsuarioLocalizacao}',
    SSO_ENABLED: '#{pjeUtil.isSSOAuthenticationEnabled()}',
    // ...
};

// Angular solicita dados
window.addEventListener("message", receiveMessage, false);
function receiveMessage(event) {
    if (event.data.NG_CLIENT) {
        window.frames["ngFrame"].postMessage(pjePayload, pje2UrlCliente);
    }
    if (event.data.RELOAD_PAGE) {
        window.location = event.data.RELOAD_URL;
    }
}
```

---

## Componentes Customizados Principais

### Formulários (wi:)

| Tag | Função |
|---|---|
| `wi:inputText` | Input com label, validação, máscara |
| `wi:inputDate` | Datepicker |
| `wi:inputCpf` | CPF com máscara e validação |
| `wi:inputCnpj` | CNPJ com máscara e validação |
| `wi:selectOneMenu` | Dropdown |
| `wi:selectOneMenuEntity` | Dropdown com entidade JPA |
| `wi:selectOneMenuEnum` | Dropdown com enum |
| `wi:suggest` | Autocomplete |
| `wi:editor` | Editor de texto |
| `wi:fileUpload` | Upload de arquivo |
| `wi:inputMonetary` | Valor monetário |
| `wi:form` | Formulário completo (gera campos automaticamente) |
| `wi:dataForm` | Formulário de dados |
| `wi:searchForm` | Formulário de busca |

### Grids (wi:)

| Tag | Função |
|---|---|
| `wi:dataTable` | Tabela com paginação |
| `wi:datagrid` | Grid de dados |
| `wi:datagridSearch` | Grid com busca |
| `wi:column` | Coluna genérica |
| `wi:columnDateTime` | Coluna de data |
| `wi:columnBoolean` | Coluna sim/não |
| `wi:columnValorMonetario` | Coluna monetária |
| `wi:toolBar` | Barra de ferramentas (editar/remover) |

### PJe Específicos (pje:)

| Tag | Função |
|---|---|
| `pje:assinatura` | Assinatura digital |
| `pje:assinador` | Componente assinador |
| `pje:pjeOffice` | Integração PJe Office |
| `pje:autosDigitais` | Visualização de autos |
| `pje:ckEditor` | Editor CKEditor |
| `pje:editorLibreOffice` | Editor LibreOffice Online |
| `pje:uploadProcessoDocumento` | Upload de documento processual |
| `pje:paginador` | Paginação customizada |
| `pje:ngFrame` | Frame Angular |
| `pje:filtroDinamico` | Filtro dinâmico |
| `pje:visualizadorDocumentoPdf` | Visualizador PDF |

---

## Validações

### Abordagem: Hibernate Validator + Bean Validation

```java
// Nas entidades (pje-comum)
@NotNull
@Length(max = 100)
@Column(name = "ds_nome")
public String getNome() { ... }
```

### Validação Client-Side

- Máscaras via componentes customizados (`wi:inputCpf`, `wi:inputCnpj`)
- `required="true"` nos campos JSF
- JavaScript para validações pontuais

### Validação Server-Side

- Hibernate Validator nas entidades
- Validação programática nos Homes (FacesMessages)
- PhaseListener customizado (`PainelExpiredPhaseListener`)

### Sem @FacesValidator

O projeto **não usa** `@FacesValidator`. Validações são feitas via:
1. Hibernate Validator (anotações nas entidades)
2. Lógica nos Homes/Actions
3. Componentes customizados com validação embutida

---

## Conversores

### Registrados em faces-config.xml

```xml
<converter>
    <converter-id>SelectConverter</converter-id>
    <converter-class>br.com.infox.converter.SelectConverter</converter-class>
</converter>
```

### Conversor Principal: SelectConverter

Usado via taglib:
```xml
<pje:select-converter />
```

Converte entre objetos de entidade e seus IDs para uso em dropdowns.

### Sem @FacesConverter

Conversores são definidos em XML, não via anotações.

---

## Configuração JSF

### faces-config.xml

```xml
<faces-config version="1.2">
    <application>
        <message-bundle>messages</message-bundle>
        <locale-config>
            <default-locale>pt_BR</default-locale>
        </locale-config>
        <view-handler>com.sun.facelets.FaceletViewHandler</view-handler>
    </application>
    <lifecycle>
        <phase-listener>br.com.itx.util.PainelExpiredPhaseListener</phase-listener>
    </lifecycle>
</faces-config>
```

### web.xml (Configurações JSF)

```xml
<context-param>
    <param-name>com.sun.faces.numberOfViewsInSession</param-name>
    <param-value>4</param-value>  <!-- ViewState limitado a 4 views -->
</context-param>
<context-param>
    <param-name>com.sun.faces.numberOfLogicalViews</param-name>
    <param-value>15</param-value>
</context-param>
<context-param>
    <param-name>facelets.DEVELOPMENT</param-name>
    <param-value>false</param-value>
</context-param>
<context-param>
    <param-name>facelets.SKIP_COMMENTS</param-name>
    <param-value>true</param-value>
</context-param>
```

---

## Problemas de Performance Identificados

### 1. ViewState Limitado mas Potencialmente Grande

```xml
numberOfViewsInSession = 4
numberOfLogicalViews = 15
```

Com 180+ módulos de tela e componentes RichFaces pesados, o ViewState serializado pode ser grande.

### 2. Tabelas sem Paginação

```xml
<!-- Padrão encontrado em várias telas -->
<rich:dataTable value="#{home.gruposVinculados}" var="vinculo" rows="20">
```

Muitas tabelas usam `rows="20"` (paginação client-side do RichFaces), mas **não há paginação server-side** — todos os dados são carregados na memória.

### 3. SESSION Scoped com @Startup (25+ componentes)

```java
@Scope(ScopeType.SESSION)
@BypassInterceptors
@Startup  // Carrega imediatamente ao criar sessão
public class ModeloDocumentoAction { ... }
```

**5 componentes com @Startup** carregam dados do banco na criação de cada sessão.

### 4. Conversação Longa com EntityManager

```xml
<core:manager conversation-timeout="${conversation_timeout}" />
<!-- conversation_timeout = 600000ms (10 minutos) -->
```

O EntityManager (com todos os objetos managed) vive por até 10 minutos.

### 5. RichFaces 3.3 sem Compressão Eficiente

```xml
<context-param>
    <param-name>org.ajax4jsf.COMPRESS_SCRIPT</param-name>
    <param-value>true</param-value>
</context-param>
```

Compressão habilitada, mas RichFaces 3.3 gera muito JavaScript/CSS inline.

### 6. Suggest Beans em SESSION

```java
@Scope(ScopeType.SESSION)
public class PessoaSuggestBean extends AbstractSuggestBean<Pessoa> { }
```

Beans de autocomplete na sessão mantêm resultados de busca na memória do servidor.

### 7. Árvores Hierárquicas Carregadas Inteiras

```java
// TreeHandler carrega toda a árvore com JOIN FETCH
"select distinct n from AssuntoTrf n left join fetch n.assuntoTrfList f"
```

Árvores de Assuntos, Classes Judiciais e Tipos de Pessoa são carregadas inteiras na memória.

---

## Padrões Encontrados

### Padrão CRUD (tabbedTemplate)

```
1. Usuário acessa *.seam
2. Template renderiza aba "Pesquisa" (searchGrid)
3. Usuário busca → AJAX reRender da tabela
4. Usuário clica "Editar" → aba "Formulário" (form)
5. Usuário salva → flush() → volta para pesquisa
```

### Padrão de Comunicação AJAX

```
1. a:commandButton com action="#{home.metodo()}"
2. reRender="componente1, componente2" (partial update)
3. onclick="showLoading();" (feedback visual)
4. oncomplete="hideLoading();" (fim do loading)
```

### Padrão de Região (Otimização)

```xml
<a:region renderRegionOnly="true">
    <!-- Apenas esta região é processada no servidor -->
    <!-- Reduz ViewState enviado/processado -->
</a:region>
```

### Padrão de Integração Angular

```
1. Página JSF carrega template com iframe
2. iframe aponta para Angular SPA
3. JSF envia constantes via postMessage
4. Angular usa REST APIs do PJe
5. Angular pode solicitar reload da página JSF
```

---

## Riscos Encontrados

### Críticos

| # | Risco | Impacto |
|---|---|---|
| 1 | **RichFaces 3.3 EOL** | Sem patches de segurança, vulnerabilidades conhecidas (CVEs) |
| 2 | **JSF 1.2 obsoleto** | Sem suporte, sem melhorias de performance |
| 3 | **25 componentes SESSION** | Consumo de memória por sessão (~5-10MB estimado) |
| 4 | **5 @Startup SESSION** | Queries ao banco na criação de cada sessão |
| 5 | **Encoding ISO-8859-1** | Problemas com caracteres especiais, incompatível com padrões modernos |

### Altos

| # | Risco | Impacto |
|---|---|---|
| 6 | **Conversação de 10 min** | EntityManager acumula objetos por 10 minutos |
| 7 | **Tabelas sem paginação server-side** | Carrega todos os registros na memória |
| 8 | **ViewState server-side (4 views)** | Pode causar ViewExpiredException com navegação rápida |
| 9 | **Árvores carregadas inteiras** | Assuntos/Classes com milhares de nós na memória |
| 10 | **Suggest beans em SESSION** | Resultados de busca acumulam na sessão |

### Médios

| # | Risco | Impacto |
|---|---|---|
| 11 | **Iframe para Angular** | Duas aplicações na mesma página, dobro de memória |
| 12 | **100+ tags customizadas** | Difícil manutenção, sem documentação |
| 13 | **jQuery + RichFaces JS** | Conflitos potenciais de DOM |
| 14 | **Sem lazy loading de JS** | Todo JS carregado no page load |
| 15 | **CKEditor + LibreOffice Online** | Dois editores pesados disponíveis |

---

## Resumo da Arquitetura Frontend

```
┌─────────────────────────────────────────────────────────────────┐
│                         BROWSER                                   │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ JSF 1.2 + Facelets + RichFaces 3.3                      │    │
│  │                                                          │    │
│  │  Templates (tabbedTemplate, template, simpleTemplateNg)  │    │
│  │  ├── header.xhtml (menu, notificações)                   │    │
│  │  ├── sidebar.xhtml (navegação)                           │    │
│  │  └── content (searchGrid + form)                         │    │
│  │                                                          │    │
│  │  Componentes: wi:* (100+) + pje:* (30+) + rich:* + a:*  │    │
│  │  AJAX: a4j (reRender, region, queue)                     │    │
│  │  Editor: CKEditor / LibreOffice Online                   │    │
│  │  Assinatura: PJe Office / Signer                         │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                   │
│  ┌─────────────────────────────────────────────────────────┐    │
│  │ Angular 2+ (iframe)                                      │    │
│  │  - Sessão de Julgamento                                  │    │
│  │  - Módulos novos                                         │    │
│  │  - Comunicação: postMessage                              │    │
│  └─────────────────────────────────────────────────────────┘    │
│                                                                   │
├─────────────────────────────────────────────────────────────────┤
│ JS: jQuery + RichFaces JS + pje.js + CKEditor                    │
│ CSS: RichFaces skin + Bootstrap (parcial) + custom               │
└─────────────────────────────────────────────────────────────────┘
```

### Métricas Estimadas

| Métrica | Valor |
|---|---|
| Páginas XHTML | ~180+ módulos (cada pasta = 1 funcionalidade) |
| Templates | ~10 variantes |
| Tags customizadas | 130+ |
| Componentes SESSION | 25 |
| Componentes CONVERSATION | 100+ |
| Taglibs | 7 |
| Encoding | ISO-8859-1 |
| Timeout de conversação | 10 minutos |
| Views na sessão | 4 (máximo) |
| Logical views | 15 |
