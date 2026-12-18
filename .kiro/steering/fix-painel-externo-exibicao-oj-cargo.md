---
inclusion: manual
---
# Fix: Exibição Condicional de Órgão Julgador e Cargo no Painel Externo 1G

## Problema

No painel do usuário externo (advogado/procurador), as abas de acervo (`abaAcervo.xhtml`) e expedientes (`abaExpedientes.xhtml`) exibem o nome do órgão julgador e o cargo do magistrado para todos os processos. O cliente solicitou que essas informações sejam exibidas **apenas** para órgãos julgadores específicos, configuráveis via parâmetro do sistema.

---

## Histórico de Versões da Lógica

### Versão anterior (omissão por cargo)

Usava o parâmetro `pje:painelExterno:idsCargoOmitido` e o método `isCargoOmitidoPorParametro(Integer idOrgaoJulgadorCargo)` para **ocultar** o cargo de IDs específicos. O `rendered` nos XHTMLs usava negação: `not isCargoOmitidoPorParametro(...)`.

### Versão atual (exibição por órgão julgador)

Usa o parâmetro `pje:painelExterno:idsOrgaoJulgadorExibeOJCargo` e o método `isOrgaoJulgadorExibivel(Integer idOrgaoJulgador)` para **mostrar** órgão julgador e cargo **apenas** para órgãos julgadores cujos IDs estejam na lista. O `rendered` nos XHTMLs usa sem negação: `isOrgaoJulgadorExibivel(...)`.

---

## Parâmetro do Sistema

| Parâmetro | Valor | Descrição |
|---|---|---|
| `pje:painelExterno:idsOrgaoJulgadorExibeOJCargo` | `101,102,103` | IDs dos órgãos julgadores que devem exibir OJ e cargo no painel externo, separados por vírgula |

Cadastrar/alterar em: `http://localhost:8080/pje/Parametro/listView.seam`

Se o parâmetro estiver **vazio ou ausente**, nenhum órgão julgador exibe OJ e cargo (comportamento padrão = oculto para todos).

---

## Arquivos Modificados

### 1. `PainelUsuarioExternoAbaExpedientesAction.java`

**Pacote:** `br.jus.cnj.pje.view`

**Método substituído:**

```java
// ANTES
public boolean isCargoOmitidoPorParametro(Integer idOrgaoJulgadorCargo) {
    String param = parametroUtil.getParametro("pje:painelExterno:idsCargoOmitido");
    if (param == null || param.trim().isEmpty() || idOrgaoJulgadorCargo == null) {
        return false;
    }
    return Util.listaContem(param, String.valueOf(idOrgaoJulgadorCargo));
}

// DEPOIS
public boolean isOrgaoJulgadorExibivel(Integer idOrgaoJulgador) {
    String param = parametroUtil.getParametro("pje:painelExterno:idsOrgaoJulgadorExibeOJCargo");
    if (param == null || param.trim().isEmpty() || idOrgaoJulgador == null) {
        return false;
    }
    return Util.listaContem(param, String.valueOf(idOrgaoJulgador));
}
```

**Diferenças-chave:**
- Argumento mudou de `idOrgaoJulgadorCargo` para `idOrgaoJulgador`
- Nome do parâmetro mudou
- Semântica invertida: antes retornava `true` para ocultar; agora retorna `true` para exibir

### 2. `abaAcervo.xhtml`

**Caminho:** `pje-web/src/main/webapp/Painel/painel_usuario_externo/include/abaAcervo.xhtml`

**Variável de linha:** `p` (ProcessoTrf)

```xml
<!-- ANTES -->
<h:outputText value=" - #{p.consultaProcessoTrf.orgaoJulgadorCargo}"
    rendered="#{not empty p.consultaProcessoTrf.orgaoJulgadorCargo
        and not painelUsuarioExternoAbaExpedientesAction.isCargoOmitidoPorParametro(p.consultaProcessoTrf.idOrgaoJulgadorCargo)}"/>

<!-- DEPOIS -->
<h:outputText value=" - #{p.consultaProcessoTrf.orgaoJulgadorCargo}"
    rendered="#{not empty p.consultaProcessoTrf.orgaoJulgadorCargo
        and painelUsuarioExternoAbaExpedientesAction.isOrgaoJulgadorExibivel(p.consultaProcessoTrf.idOrgaoJulgador)}"/>
```

**Mudanças:**
- Removida a negação (`not`)
- Argumento trocado: `idOrgaoJulgadorCargo` → `idOrgaoJulgador`
- Nome do método trocado

### 3. `abaExpedientes.xhtml`

**Caminho:** `pje-web/src/main/webapp/Painel/painel_usuario_externo/include/abaExpedientes.xhtml`

**Variável de linha:** `exp` (ProcessoParteExpediente)

```xml
<!-- ANTES -->
<h:outputText value=" - #{exp.processoJudicial.consultaProcessoTrf.orgaoJulgadorCargo}"
    rendered="#{not empty exp.processoJudicial.consultaProcessoTrf.orgaoJulgadorCargo
        and not painelUsuarioExternoAbaExpedientesAction.isCargoOmitidoPorParametro(exp.processoJudicial.consultaProcessoTrf.idOrgaoJulgadorCargo)}"/>

<!-- DEPOIS -->
<h:outputText value=" - #{exp.processoJudicial.consultaProcessoTrf.orgaoJulgadorCargo}"
    rendered="#{not empty exp.processoJudicial.consultaProcessoTrf.orgaoJulgadorCargo
        and painelUsuarioExternoAbaExpedientesAction.isOrgaoJulgadorExibivel(exp.processoJudicial.consultaProcessoTrf.idOrgaoJulgador)}"/>
```

**Mudanças idênticas** às do `abaAcervo.xhtml`.

---

## Campos Relevantes em `ConsultaProcessoTrfSemFiltro`

| Campo Java | Coluna | Descrição |
|---|---|---|
| `idOrgaoJulgador` | `id_orgao_julgador` | ID do órgão julgador — usado como argumento do método |
| `orgaoJulgador` | `ds_orgao_julgador` | Nome do órgão julgador |
| `idOrgaoJulgadorCargo` | `id_orgao_julgador_cargo` | ID do cargo (não mais usado nesta lógica) |
| `orgaoJulgadorCargo` | `ds_orgao_julgador_cargo` | Nome do cargo — exibido quando `isOrgaoJulgadorExibivel` retorna `true` |

Os campos `idOrgaoJulgador` e `orgaoJulgadorCargo` são populados pela query nativa em `ProcessoParteExpedienteDAO` e mapeados por índice posicional em `ProcessoParteExpedienteTransform` (índices 62 e 63, adicionados no fix `fix-orgao-julgador-cargo-painel-externo.md`).

---

## Comportamento por Cenário

| Parâmetro | idOrgaoJulgador | Resultado |
|---|---|---|
| Vazio/ausente | qualquer | OJ e cargo **ocultos** |
| `101,102` | `101` | OJ e cargo **exibidos** |
| `101,102` | `103` | OJ e cargo **ocultos** |
| `101,102` | `null` | OJ e cargo **ocultos** |

---

## Escopo da Funcionalidade

- Afeta **apenas** o painel do usuário externo (advogado/procurador)
- Aplica-se ao ambiente **1G** (`parametroUtil.isPrimeiroGrau() == true`)
- O painel interno (servidor/magistrado) usa queries e telas diferentes — **não impactado**
- O bean `PainelUsuarioExternoAbaExpedientesAction` tem escopo `@Scope(ScopeType.PAGE)`

---

## Observações Técnicas

- Arquivos Java e XHTML em encoding **ISO-8859-1** com quebras de linha **CRLF** — edições feitas via programa Java auxiliar para preservar encoding
- `Util.listaContem(String lista, String valor)` verifica se `valor` está na lista separada por vírgula
- `ParametroUtil.getParametro(String nome)` retorna `null` se o parâmetro não existir no banco
- A verificação `param == null || param.trim().isEmpty()` garante que, sem configuração, nada é exibido (fail-safe)
