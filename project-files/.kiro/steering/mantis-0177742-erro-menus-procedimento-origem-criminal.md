---
inclusion: manual
---

# Mantis 0177742 - Erro inesperado nos menus de cadastro de Procedimento de Origem (Criminal)

## Mantis

**0177742** - ERRO NOS MENUS DE CADASTRO DE PROCEDIMENTO DE ORIGEM.

Ocorre em **qualquer ambiente** (produção, teste, homologação, desenvolvimento).

---

## Reclamação

É apresentado "erro inesperado" ao tentar efetuar **qualquer ação** (pesquisar,
editar, excluir, etc.) nos seguintes menus (perfil Administrador/SETIC, PJe 1G ou 2G):

- Configuração → Criminal → Órgão do procedimento de origem
- Configuração → Criminal → Tipo de origem
- Configuração → Criminal → Tipo de procedimento de origem
- Configuração → Serviços → Criminal → Órgão do procedimento de origem
- Configuração → Serviços → Criminal → Tipo de origem
- Configuração → Serviços → Criminal → Tipo de procedimento de origem

### Passos para reproduzir

1. Acessar PJe 1G ou 2G com perfil Administrador/SETIC.
2. No menu hambúrguer, digitar "origem".
3. Selecionar qualquer menu acima e tentar pesquisar/editar/excluir.

URL de exemplo: `http://<host>:8080/pje/OrgaoProcedimentoOriginario/listView.seam`
(ao clicar em editar, dispara o erro).

---

## Stacktrace (trecho relevante)

```
javax.servlet.ServletException: javax.faces.FacesException: java.lang.IllegalStateException
    ...
    at br.jus.cnj.pje.integracao.pje2.LocalNetworkPolicyFilter.doFilter(LocalNetworkPolicyFilter.java:39)
    ...
Caused by: javax.faces.FacesException: java.lang.IllegalStateException
    at org.ajax4jsf.component.UIDataAdaptorBase.iterate(UIDataAdaptorBase.java:1050)
    ...
Caused by: java.lang.IllegalStateException
    at com.sun.faces.context.FacesContextImpl.assertNotReleased(FacesContextImpl.java:405)
    at com.sun.faces.context.FacesContextImpl.addMessage(FacesContextImpl.java:330)
    at br.jus.cnj.pje.view.EntityRestDataModel.walk(EntityRestDataModel.java:79)
    at org.ajax4jsf.component.UIDataAdaptorBase.walk(UIDataAdaptorBase.java:1156)
    at org.ajax4jsf.component.UIDataAdaptorBase.iterate(UIDataAdaptorBase.java:1048)
```

---

## Diagnóstico — o erro visível é uma MÁSCARA

### O que o `IllegalStateException` realmente significa

O `IllegalStateException` vindo de `FacesContextImpl.assertNotReleased` significa que o
código tentou usar um `FacesContext` **que já foi liberado (`release()`)**.

Esse `addMessage` (linha 79 de `EntityRestDataModel`) **só é executado dentro de um
`catch`**. Ou seja, a sequência real é:

```java
try{
    this.doSearch(pageIndex, numberOfLines);   // <-- ISSO FALHA PRIMEIRO (erro real)
    for(E e: this.page.getContent()){ ... }
} catch (Exception e) {
    e.printStackTrace();                        // erro real vai SÓ para o log do servidor
    FacesMessage msg = new FacesMessage("Erro ao tentar recuperar os registros: ...");
    this.context.addMessage(null, msg);         // linha 79 -> IllegalStateException (MÁSCARA)
}
```

1. O RichFaces chama `walk()` para renderizar o `dataTable`.
2. `doSearch()` → `BaseRestClient.searchResources()` tenta chamar o microserviço
   **Criminal (PJe 2.0)** via gateway e **lança uma exceção** (o erro de verdade).
3. Cai no `catch`, que tenta exibir a mensagem com `addMessage`.
4. Como isso acontece na fase de render do RichFaces, o `FacesContext` não aceita a
   mensagem → dispara o `IllegalStateException`, que "vaza" para a tela e **esconde o
   erro real** (que ficou só no `e.printStackTrace()`, no log do servidor).

Por isso **nenhuma ação funciona** (pesquisar/editar/excluir): todas dependem da mesma
comunicação REST com o Criminal, que está quebrada.

### Por que o `this.context` está liberado

- `OrgaoProcedimentoOriginarioAction` (e as actions irmãs: `TipoOrigemAction`,
  `TipoProcedimentoOrigemAction`) têm escopo **PAGE** — sobrevivem entre requisições
  da mesma view.
- O `facesContext` é injetado pelo Seam (`@In(required = false) FacesContext
  facesContext` em `BaseRestAction`) apenas durante a invocação do método.
- Ao criar o `EntityRestDataModel`, o `FacesContext` **daquela requisição** é guardado
  no campo `this.context`. Em uma requisição AJAX posterior (editar/pesquisar), o
  `walk()` recebe um `FacesContext` novo por parâmetro, mas o `catch` usava o
  `this.context` antigo — já liberado.

O mesmo defeito existia em `getRowCount()`.

### Causa raiz da falha da chamada REST (o erro que estava mascarado)

A classe `br.jus.cnj.pje.integracao.pje2.LocalNetworkPolicyFilter` que aparece no
stacktrace **NÃO existe neste workspace** (confirmado: sem arquivo `.java`, sem
ocorrência em grep, sem registro no `web.xml` — o pacote `integracao.pje2` só tem
`CorsFilter`, `LogFilter`, `RestFilter`, `SoapFilter`). Ele foi introduzido em uma
versão/entrega de "ações de segurança" posterior ao código deste checkout.

Pelo nome e posição na cadeia de filtros, é um **filtro de política de rede local**:
bloqueia requisições consideradas internas/para a rede local. As chamadas REST dessas
telas saem do pje-web para o **gateway/serviço Criminal**, que na maioria dos ambientes
resolve para um host interno do cluster — exatamente o tráfego que esse filtro
bloquearia. Isso explica o "ocorre em qualquer ambiente".

**Suspeito nº 2 (configuração):** a resolução da URL do gateway Criminal
(`getUrlCriminalGatewayService`) retorna `null` quando a URL é inválida — e
`isUrlValida` **exige `https` em modo produção**. Uma URL `http://...` em produção, ou
Eureka sem instância registrada, também derruba todas as chamadas.

---

## Correção aplicada (neste workspace)

Arquivo: `pje-web/src/main/java/br/jus/cnj/pje/view/EntityRestDataModel.java`

A correção **não resolve a causa raiz** (que está fora deste repositório, no
`LocalNetworkPolicyFilter` / configuração de rede). Ela **remove o erro-máscara**,
fazendo o sistema exibir a mensagem de erro real em vez de travar com o
`IllegalStateException`.

### 1. `walk()` — usar o `FacesContext` recebido por parâmetro (fresco)

```java
} catch (Exception e) {
    e.printStackTrace();
    FacesMessage msg = new FacesMessage(String.format("Erro ao tentar recuperar os registros: %s", e.getLocalizedMessage()));
    FacesContext currentContext = context != null ? context : FacesContext.getCurrentInstance();
    if (currentContext != null && !currentContext.getRenderResponse()) {
        currentContext.addMessage(null, msg);
    }
}
```

### 2. `getRowCount()` — usar `FacesContext.getCurrentInstance()` (corrente)

```java
} catch (ClientErrorException e) {
    e.printStackTrace();
    FacesMessage msg = new FacesMessage(String.format("Erro ao tentar recuperar os registros: %s", e.getLocalizedMessage()));
    FacesContext currentContext = FacesContext.getCurrentInstance();
    if (currentContext != null && !currentContext.getRenderResponse()) {
        currentContext.addMessage(null, msg);
    }
    count = 0;
}
```

Em ambos: usa o contexto corrente (nunca o campo capturado no construtor), com guarda
de nulo e checagem `!getRenderResponse()` para não tentar `addMessage` em contexto
inválido/liberado. `FacesContext` já estava importado.

Como `EntityRestDataModel` é compartilhado por **todas** as telas REST criminais, a
correção cobre de uma vez as seis telas do chamado.

### Observações de processo

- Arquivo é ASCII/CRLF; editado via programa Java auxiliar com `Charset.forName("ISO-8859-1")`,
  verificando **0** corrupção (`EF BF BD`), conforme `editar-arquivos-iso8859.md` /
  `git-regras.md`. Temporários removidos.
- Compilação offline do `pje-web` (`mvn -o -q -DskipTests compile -pl pje-web -am`)
  concluída com **BUILD SUCCESS**.
- Nenhum commit/push realizado — alterações no working tree para revisão manual.

---

## Como diagnosticar a causa REAL no ambiente do chamado

O erro real está no **log do servidor** (não na tela), pois o `catch` faz
`e.printStackTrace()`. No log do JBoss/WildFly, procurar **imediatamente antes** do
`IllegalStateException` por:

- `ConnectException` / `connection refused` / timeout → `LocalNetworkPolicyFilter` ou
  rede bloqueando a saída para o gateway/Criminal.
- HTTP 403 de um `PjeErrorDetail` → filtro de política de rede recusou (Forbidden).
- `NullPointerException` em `client.target(null)` → URL do gateway Criminal veio
  nula/inválida (ex.: `http` em produção reprovado por `isUrlValida`, Eureka sem
  instância).

Endpoints que essas telas chamam (para testar direto no Postman/curl):

```
POST {gatewayCriminal}/criminal/orgaosProcedimentoOriginario/pesquisar?page=0&size=10
POST {gatewayCriminal}/criminal/tiposOrigem/pesquisar?page=0&size=10
POST {gatewayCriminal}/criminal/tiposProcedimentoOrigem/pesquisar?page=0&size=10
```

Edição: `PUT {gatewayCriminal}/criminal/<recurso>`
Exclusão: `DELETE {gatewayCriminal}/criminal/<recurso>/{id}`

---

## Como apontar um microserviço Criminal LOCAL para simular/depurar

Útil para reproduzir o fluxo das telas criminais em ambiente de desenvolvimento, com o
Criminal rodando localmente (ex.: Swagger em `http://localhost:8480/v2/api-docs?group=criminal-v1`).

### Como a URL do Criminal é resolvida

Os clients dessas telas estendem `CriminalBaseRestClient`, cujo `getGatewayPath()` chama
`PjeEurekaRegister.getUrlCriminalGatewayService(false, false)`:

```java
String urlCriminal = ConfiguracaoIntegracaoCloud.getUrlCriminalService(); // 1. URL do criminal
if (StringUtil.isEmpty(urlCriminal)) {
    urlCriminal = getUrlGatewayService(secure);                            // 2. senão, gateway/Eureka
}
if(!isUrlValida(urlCriminal)) {                                            // 3. valida
    return null;                                                           //    inválida -> null -> quebra
}
return urlCriminal; // appendCriminalPath=false -> NÃO acrescenta "/criminal/"
```

`getUrlCriminalService()` lê o parâmetro/variável **`ENV_PJE2_CLOUD_URL_CRIMINAL`**
(ou o parâmetro de sistema `pje2.cloud.urlCriminal`). Se preenchido, o código **nem toca
no Eureka** para essas telas — usa a URL direto. Logo, não precisa do gateway/Eureka
rodando.

URL final montada: `{urlCriminal} + getServicePath() + "/" + getSearchPath()`, onde
`getServicePath()` já inclui o prefixo `/criminal/...`. Ex.:
`http://localhost:8480/criminal/orgaosProcedimentoOriginario/pesquisar`.

Portanto a base a configurar é **sem** o `/criminal` final: `http://localhost:8480`.

### Como `getParametro` resolve o valor (ordem de precedência)

Em `br.com.infox.cliente.util.ParametroUtil`, `getParametro(nome)` resolve nesta ordem:

1. `System.getenv(nome)` — variável de ambiente
2. `System.getProperty(nome)` — propriedade `-D` da JVM
3. Banco de dados (`tb_parametro`)
4. `integracao.properties`

Portanto **`-DENV_PJE2_CLOUD_URL_CRIMINAL=http://localhost:8480` funciona** (cai no
`System.getProperty`).

> Atenção ao NOME: `getUrlCriminalService()` busca pela chave exata
> `ENV_PJE2_CLOUD_URL_CRIMINAL` (não `pje2.cloud.urlCriminal`). Use esse nome no `-D`.

### Passo a passo

**1. Confirmar o context path do Criminal local** (via curl/Postman):

```bash
curl -i -X POST "http://localhost:8480/criminal/orgaosProcedimentoOriginario/pesquisar?page=0&size=10" \
  -H "Content-Type: application/json" \
  -d '{}'
```

- 200 com JSON paginado → base correta é `http://localhost:8480`.
- 404 → context path é outro; ajustar a base.

**2. Configurar o apontamento.** Três opções (precedência: env var > `-D` > banco >
properties):

- **Variável de ambiente (JAVA_OPTS via bash, temporário):**
  ```bash
  export JAVA_HOME="C:/devTJPE/servicos/java/jdk8u232-b09"
  export JAVA_OPTS="$JAVA_OPTS -DENV_PJE2_CLOUD_URL_CRIMINAL=http://localhost:8480"
  # 1G:
  "C:/devTJPE/servicos/jboss-eap-7.0/bin/standalone.bat"
  # 2G:
  "C:/devTJPE/servicos/jboss-eap-7.0/bin/standalone2.bat"
  ```
  > Se o JBoss for iniciado pela task do VS Code (não pelo bash), o `export` do terminal
  > não afeta a task — nesse caso use a opção do `.conf.bat`.

- **Fixar no `.conf.bat` (persistente):** adicionar no fim de `standalone.conf.bat` (1G)
  e/ou `standalone2.conf.bat` (2G):
  ```bat
  set "JAVA_OPTS=%JAVA_OPTS% -DENV_PJE2_CLOUD_URL_CRIMINAL=http://localhost:8480"
  ```

- **Parâmetro no banco (tela `Parametro/listView.seam`):**
  ```
  pje2.cloud.urlCriminal = http://localhost:8480
  ```

**3. Garantir modo NÃO-produção.** `isUrlValida` só aceita `http` quando a aplicação
**não** está em modo produção. Em dev o 1G já sobe com `-Dpje.producao=false`. Com
`https` funcionaria em produção também.

**4. Reiniciar o JBoss** (se usou `-D`/`.conf.bat`) e testar
`OrgaoProcedimentoOriginario/listView.seam`.

### Pontos de atenção

- **Autenticação Basic:** o legado envia `Authorization: Basic base64(loginUsuario:pje2.criminal.password)`
  + cookie `JSESSIONID`. Se o Criminal local exige validação, configurar
  `pje2.criminal.username`/`pje2.criminal.password` compatíveis. Em dev com segurança
  aberta, ignora.
- **Sem CORS:** é chamada server-to-server (JBoss → localhost:8480); não há CORS de
  navegador. O `LocalNetworkPolicyFilter` não existe neste workspace local, então não
  bloqueia aqui.

---

## Arquivos de Referência

| Arquivo | Papel |
|---|---|
| `pje-web/.../view/EntityRestDataModel.java` | **Alterado** — origem do erro-máscara; `walk()` e `getRowCount()` corrigidos |
| `pje-web/.../view/OrgaoProcedimentoOriginarioAction.java` | Action PAGE-scoped da tela; cria o `EntityRestDataModel` guardando o `facesContext` |
| `pje-web/.../view/BaseRestAction.java` | Base das actions REST; injeta `@In FacesContext facesContext` e `page` |
| `pje-web/.../webservice/client/BaseRestClient.java` | `searchResources`/`countResources`/`getInvocationDefaults`/`getGatewayPath`; trata resposta não-200 (PjeErrorDetail/PJeRuntimeException) |
| `pje-web/.../webservice/client/CriminalBaseRestClient.java` | Sobrescreve `getGatewayPath()` → `getUrlCriminalGatewayService(false,false)` |
| `pje-web/.../webservice/client/criminal/OrgaoProcedimentoOriginarioRestClient.java` | Client concreto: `getServicePath()="/criminal/orgaosProcedimentoOriginario"`, `getSearchPath()="pesquisar"`, `isBasicAuth()=true` |
| `pje-web/.../webservice/client/criminal/TipoOrigemRestClient.java` | `getServicePath()="/criminal/tiposOrigem"` |
| `pje-web/.../webservice/client/criminal/TipoProcedimentoOrigemRestClient.java` | `getServicePath()="/criminal/tiposProcedimentoOrigem"` |
| `pje-web/.../webservice/PjeEurekaRegister.java` | `getUrlCriminalGatewayService`, `getUrlGatewayService`, `isUrlValida` (exige https em produção) |
| `pje-web/.../nucleo/ConfiguracaoIntegracaoCloud.java` | `getUrlCriminalService()` → lê `ENV_PJE2_CLOUD_URL_CRIMINAL` / `pje2.cloud.urlCriminal` |
| `br.com.infox.cliente.util.ParametroUtil` | `getParametro`: ordem env var → `-D` → banco → properties |
| `br.jus.cnj.pje.integracao.pje2.LocalNetworkPolicyFilter` | **NÃO existe neste workspace** — filtro de segurança novo, principal suspeito da causa raiz no ambiente do chamado |
