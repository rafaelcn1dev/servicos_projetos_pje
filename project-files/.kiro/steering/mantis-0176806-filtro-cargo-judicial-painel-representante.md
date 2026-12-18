---
inclusion: manual
---
# Mantis 0176806 - Filtro de Cargo Judicial no Painel do Representante Processual (1G)

## Mantis

**0176806** - [PJe 1G] Criação de filtro (cargo judicial) no Painel do Representante
Processual.

## Reclamação / Objetivo

Com a instalação dos Gabinetes de Agilização Processual e dos Núcleos 4.0, foram criados
vários **cargos judiciais** (gabinetes) em cada órgão julgador. A Defensoria Pública
solicitou a disponibilização de um filtro por **"cargo judicial"** no Painel do
Representante Processual, para:

- Identificar e separar os expedientes vindos da Central de Agilização Processual (cujos
  gabinetes já têm numeração própria no TJPE).
- Permitir o direcionamento (automático, via regra de caixa/subcaixa) desses expedientes
  para as respectivas subcaixas da Defensoria, reduzindo a triagem manual na caixa de
  entrada da Comarca do Recife.

## Escopo Confirmado (importante)

O filtro foi implementado em **DUAS abas** do Painel do Representante Processual (painel
do usuário externo — advogado / procurador / defensor público):

| Aba | Tela (print do chamado) | Bean Seam | VO de critérios |
|---|---|---|---|
| **Acervo** | "Painel do Advogado" > ACERVO (lupa → painel de pesquisa) | `PainelUsuarioExternoAction` | `ConsultaProcessoVO` |
| **Expedientes** | aba EXPEDIENTES (mesma lupa) | `PainelUsuarioExternoAbaExpedientesAction` | `PesquisaExpedientesVO` |

> O print do chamado aponta a aba **Acervo** (retângulo vermelho ao lado do combo
> "Prioridade", dentro do dropdown de filtros que abre ao clicar na lupa). O texto do
> e-mail fala de expedientes/intimações. Por isso o filtro foi colocado **nas duas abas**.

Posição na UI: o novo combo **"Cargo judicial"** fica logo após os combos "Órgão julgador"
e "Órgão julgador Colegiado", antes do combo "Prioridade", dentro do `divCampos` (dropdown
de pesquisa que abre na lupa).

---

## Arquitetura da Solução (idêntica nas duas abas)

Em ambas as abas o padrão seguido foi o **mesmo dos filtros de órgão julgador já
existentes** (`appendOrgaoJulgador` / `appendOrgaoJulgadorColegiado`), reutilizando a
coluna desnormalizada `id_orgao_julgador_cargo` da tabela `client.tb_cabecalho_processo`
(alias `ptf` nas queries nativas).

```
combo "Cargo judicial" (XHTML)
   → bean.orgaoJulgadorCargo  (getter/setter + combo populado por getCargosOrgaoJulgador())
      → bean.getCriterios...()  seta  VO.setOrgaoJulgadorCargoObj(this.orgaoJulgadorCargo)
         → VO.orgaoJulgadorCargoObj (OrgaoJulgadorCargo) + getter/setter
            → DAO.aplicarFiltros(...) → appendOrgaoJulgadorCargo(...)
                 AND ptf.id_orgao_julgador_cargo = :idOrgaoJulgadorCargo
```

### Combo dependente do órgão julgador

- O combo "Cargo judicial" é populado por `getCargosOrgaoJulgador()`, que chama
  `OrgaoJulgadorCargoManager.getOrgaoJulgadoresCargoEmExercicio(orgaoJulgador)` — ou seja,
  lista **apenas os cargos do órgão julgador selecionado** no filtro logo acima.
- Se nenhum órgão julgador estiver selecionado, retorna lista vazia
  (`Collections.emptyList()`).
- Ao trocar o órgão julgador (`a:support event="onchange"` no combo `soOrd`), o método
  `onChangeOrgaoJulgadorFiltro()` zera o cargo previamente selecionado (evita manter um
  cargo que não pertence ao novo OJ). O `a:support` faz `reRender="soCargo"`.

### Por que não precisou mexer no SELECT nem no Transform

- O filtro é aplicado **no WHERE** (`aplicarFiltros`), logo não depende de a coluna estar
  no SELECT.
- Na aba **Expedientes**, a coluna `id_orgao_julgador_cargo` já estava no SELECT e no
  `ProcessoParteExpedienteTransform` (índices 62/63) por um fix anterior de exibição
  (`fix-orgao-julgador-cargo-painel-externo.md`).
- Na aba **Acervo**, o SELECT de `getProcessosPainelExterno` **não** traz a coluna de
  cargo, e o mapeamento posicional `montaObjetoProcessoTrf` lê os índices `[0]..[22]`.
  Como **não** foi alterado o SELECT (só o WHERE), **não há risco de desalinhamento de
  índices**. O cargo é usado apenas como filtro, não é exibido como coluna no acervo.

---

## Arquivos Alterados (8 arquivos, apenas adições)

### Aba Expedientes

| Arquivo | Mudança |
|---|---|
| `pje-web/.../entidades/vo/PesquisaExpedientesVO.java` | Campo `orgaoJulgadorCargoObj` + getter/setter; entradas em `hashCode()` e `equals()` (usados por `isPesquisaAlterada()` e cache de contagem). Import de `OrgaoJulgadorCargo`. |
| `pje-web/.../view/PainelUsuarioExternoAbaExpedientesAction.java` | Campo `orgaoJulgadorCargo` + getter/setter; `getCargosOrgaoJulgador()`; `onChangeOrgaoJulgadorFiltro()`; `setOrgaoJulgadorCargoObj(...)` em `getCriteriosPesquisaExpedientesTabela()`; limpeza em `limpaPesquisaTabela()`. Imports de `OrgaoJulgadorCargo` (entidade) e `OrgaoJulgadorCargoManager`. |
| `pje-web/.../business/dao/ProcessoParteExpedienteDAO.java` | Helper `appendOrgaoJulgadorCargo(...)` (`AND ptf.id_orgao_julgador_cargo = :idOrgaoJulgadorCargo`), chamado em `aplicarFiltros` logo após `appendOrgaoJulgadorColegiado`. |
| `pje-web/.../webapp/Painel/painel_usuario_externo/include/abaExpedientes.xhtml` | Combo `soCargo` ("Cargo judicial") após OJ/colegiado; `a:support onchange reRender="soCargo"` no combo `soOrd`. |

### Aba Acervo

| Arquivo | Mudança |
|---|---|
| `pje-web/.../entidades/vo/ConsultaProcessoVO.java` | Campo `orgaoJulgadorCargoObj` + getter/setter. Import de `OrgaoJulgadorCargo`. (Não precisou mexer em hashCode — ver nota sobre `isPesquisaAlterada` abaixo.) |
| `pje-web/.../view/PainelUsuarioExternoAction.java` | Campo `orgaoJulgadorCargo` + getter/setter; `getCargosOrgaoJulgador()`; `onChangeOrgaoJulgadorFiltro()`; `setOrgaoJulgadorCargoObj(...)` em `getCriteriosPesquisaProcessos()`; limpeza em `limpaPesquisaTabela()`. Imports de `OrgaoJulgadorCargo` (entidade) e `OrgaoJulgadorCargoManager` (reordenado alfabeticamente após `CaixaAdvogadoProcuradorManager`). |
| `pje-web/.../business/dao/ProcessoJudicialDAO.java` | Helper `appendOrgaoJulgadorCargo(...)` (`AND ptf.id_orgao_julgador_cargo = :idOrgaoJulgadorCargo`, usando a constante já existente `ID_ORGAO_JULGADOR_CARGO`), chamado em `aplicarFiltros` logo após `appendOrgaoJulgadorColegiado`. |
| `pje-web/.../webapp/Painel/painel_usuario_externo/include/abaAcervo.xhtml` | Combo `soCargo` ("Cargo judicial") após OJ/colegiado; `a:support onchange reRender="soCargo"` no combo `soOrd`. |

**Total: 139 linhas adicionadas, 0 removidas.** Não foi tocado o `ProcessoTrfHome.java`
(ele já aparecia modificado por trabalho anterior do desenvolvedor, fora deste escopo).

---

## Detalhes por Camada

### VO - diferença entre campos `*Obj` e `id*`/strings

Nos dois VOs há dois conjuntos de campos de órgão julgador:
- `orgaoJulgadorObj` / `orgaoJulgadorColegiadoObj` (tipos `OrgaoJulgador`/`OrgaoJulgadorColegiado`)
  → **são os que o DAO usa para filtrar**.
- `idOrgaoJulgador` / `orgaoJulgador` (String) etc. → legado / exibição / hashCode.

Seguindo o padrão existente, o novo filtro usa um campo `*Obj`:
`orgaoJulgadorCargoObj` (tipo `OrgaoJulgadorCargo`). **Não** é necessário popular nenhum
`idOrgaoJulgadorCargo` separado no VO.

### `isPesquisaAlterada()` (detecção de filtro ativo)

- Em `ConsultaProcessoVO` (Acervo): `isPesquisaAlterada()` usa **reflection** sobre todos
  os `getDeclaredFields()` (snapshot em `salvarPesquisaInicial()`). Logo, adicionar o
  campo `orgaoJulgadorCargoObj` o inclui **automaticamente** na detecção — não precisa
  registrar manualmente. O `hashCode()` do `ConsultaProcessoVO` lista campos manualmente e
  **não inclui os `*Obj`** (nem OJ nem colegiado); por consistência, o cargo também **não**
  foi adicionado ao hashCode.
- Em `PesquisaExpedientesVO` (Expedientes): o `hashCode()`/`equals()` **incluem** os `*Obj`
  (orgaoJulgadorObj/colegiadoObj). Por isso, para manter o padrão, o `orgaoJulgadorCargoObj`
  **foi** adicionado ao `hashCode()` e `equals()` nesse VO.

### DAO - ponto de inserção do filtro

Ambos os DAOs têm um método `aplicarFiltros(...)` que monta o WHERE da query nativa e
chama helpers `appendOrgaoJulgador`/`appendOrgaoJulgadorColegiado`. O novo helper
`appendOrgaoJulgadorCargo` foi inserido **logo após** a chamada ao colegiado:

```java
private void appendOrgaoJulgadorCargo(<VO> criteriosPesquisa, Map<String, Object> params,
        StringBuilder query) {
    if (criteriosPesquisa.getOrgaoJulgadorCargoObj() != null
            && criteriosPesquisa.getOrgaoJulgadorCargoObj().getIdOrgaoJulgadorCargo() > 0) {
        query.append(" AND ptf.id_orgao_julgador_cargo = :idOrgaoJulgadorCargo ");
        params.computeIfAbsent("idOrgaoJulgadorCargo",
            k -> criteriosPesquisa.getOrgaoJulgadorCargoObj().getIdOrgaoJulgadorCargo());
    }
}
```

> No `ProcessoJudicialDAO` (Acervo) usou-se a constante já existente
> `ID_ORGAO_JULGADOR_CARGO = "idOrgaoJulgadorCargo"` (linha 94) e `params.computeIfAbsent`.
> No `ProcessoParteExpedienteDAO` (Expedientes) usou-se a string literal e
> `params.containsKey(...)` + `params.put(...)`, acompanhando o estilo local daquele
> arquivo.

**Importante (Acervo):** `aplicarFiltros` do `ProcessoJudicialDAO` é compartilhado por
`getProcessosPainelExterno` (lista), `getCountProcessos` (contagem), `getJurisdicoesAcervo`
(árvore de jurisdições) e `getCaixasAcervoJurisdicao` (contadores de caixas). Logo, inserir
o filtro num único ponto cobre lista, contagem, árvore e caixas de uma vez.

### XHTML - combo e reatividade (JSF 1.2 / RichFaces 3.3)

Padrão do combo (igual ao de órgão julgador, usando `s:selectItems` + `s:convertEntity`):

```xml
<div class="col-xs-4 col-sm-4">
    <h:outputLabel for="soCargo" value="Cargo judicial"/>
    <h:selectOneMenu id="soCargo" value="#{bean.orgaoJulgadorCargo}" styleClass="campoPesquisa">
        <s:selectItems value="#{bean.cargosOrgaoJulgador}" styleClass="campoPesquisa"
            var="v" label="#{v.descricao}" noSelectionLabel="Selecione"/>
        <s:convertEntity/>
    </h:selectOneMenu>
</div>
```

`a:support` no combo de órgão julgador (`soOrd`) para recarregar os cargos ao trocar o OJ:

```xml
<a:support event="onchange" ajaxSingle="true" limitToList="true" reRender="soCargo"
    action="#{bean.onChangeOrgaoJulgadorFiltro()}"/>
```

(`bean` = `painelUsuarioExternoAction` no Acervo; `painelUsuarioExternoAbaExpedientesAction`
no Expedientes. O label do cargo é `#{v.descricao}` — `OrgaoJulgadorCargo.getDescricao()`.)

---

## Relação com Distribuição Automática para Subcaixas

Como o filtro foi adicionado ao VO + `aplicarFiltros`, ele passa a estar disponível também
como **critério das regras de caixa/subcaixa** (distribuição automática via
`distribuirUtilizandoFiltro`), que reaproveitam o mesmo VO (`ConsultaProcessoVO` /
`PesquisaExpedientesVO`). Isso atende diretamente ao pedido da Defensoria de direcionar
automaticamente os expedientes dos Gabinetes de Agilização para as subcaixas corretas,
usando o cargo judicial (gabinete) como critério.

---

## Entidade e Manager de Cargo Judicial (referência)

| Item | Detalhe |
|---|---|
| Entidade | `br.jus.pje.nucleo.entidades.OrgaoJulgadorCargo` (tabela `tb_orgao_julgador_cargo`) |
| Label exibido | `getDescricao()` (o `toString()` é `orgaoJulgador / descricao`) |
| PK | `getIdOrgaoJulgadorCargo()` retorna `int` |
| Manager | `br.jus.cnj.pje.nucleo.manager.OrgaoJulgadorCargoManager` (`@Name("orgaoJulgadorCargoManager")`) |
| Método usado no combo | `getOrgaoJulgadoresCargoEmExercicio(OrgaoJulgador)` → cargos titular + com processos vinculados |
| Coluna desnormalizada | `client.tb_cabecalho_processo.id_orgao_julgador_cargo` (alias `ptf` nas queries) |

---

## Processo de Edição (ISO-8859-1)

Todos os `.java` e `.xhtml` do PJe são **ISO-8859-1** com quebras **CRLF**. As edições
foram feitas via **programa Java auxiliar** com `Charset.forName("ISO-8859-1")`, compilado
com o JDK em `C:/Users/rafacTJ/jdk8u232-b09` (o shell do ambiente é **bash/MINGW64**, não
cmd/PowerShell). Após cada escrita, verificou-se **0 ocorrências** de bytes `EF BF BD`
(caractere de substituição) em todos os arquivos. Chaves `{}` balanceadas em todos os
`.java`.

### Armadilhas encontradas (para referência futura)

1. **Acentos em matchers**: os comentários no fonte usam ISO-8859-1 (ex.: `// Órgão jugador
   colegiado` com `Ó` = byte 0xD3). Tentar casar esses comentários com strings `\u00f3`
   (ó minúsculo) falha. Solução: ancorar as substituições **apenas em texto ASCII** (ex.:
   na linha de código `appendOrgaoJulgadorColegiado(criteriosPesquisa, params, query);`),
   evitando os comentários acentuados.
2. **`replace()` vs substituição única**: no XHTML do Acervo, o bloco
   `<s:convertEntity/>` + `</h:selectOneMenu>` é idêntico em vários combos. Um
   `String.replace()` ingênuo inseriu o `a:support` também no combo de **Prioridade**
   (bug). Correção: ancorar pela linha **única** do `s:selectItems` do órgão julgador
   (`orgaoJulgadorManager.findAll()`) e usar substituição que **falha se houver mais de
   uma ocorrência** do matcher.
3. **CRLF**: `grep -c $'\r'` no bash do Windows pode reportar 0 CR enganosamente; a
   contagem real por bytes (`od -An -tx1 | grep -c '0d'`) confirma que os arquivos são
   CRLF (LF total == CR total). Os matchers usaram `\r\n`.

---

## Build / Validação

- **Build Maven NÃO foi validado neste ambiente**: `mvn ... compile` falha com **401
  Unauthorized** no Nexus CNJ (`https://nexus.cnj.jus.br/repository/maven-public`) porque
  faltam credenciais autenticadas no `settings.xml` local — é limitação de ambiente, não
  erro de código. Recomenda-se rodar, num ambiente autenticado:
  `mvn -s .m2/settings.xml -pl pje-web -am -DskipTests compile`.
- Validação estática realizada: encoding (0 corrupção), balanceamento de chaves, existência
  de todos os imports/métodos referenciados (`getOrgaoJulgadoresCargoEmExercicio`,
  `getIdOrgaoJulgadorCargo`, `getDescricao`, `Collections`/`List`/`ComponentUtil` já
  importados nos beans), e diffs limpos (só adições).

---

## Teste Manual Sugerido

1. Logar como representante (advogado/defensor) no **1G**.
2. **Aba Acervo**: selecionar uma jurisdição/caixa com processos → clicar na **lupa** →
   no dropdown de filtros, selecionar um **Órgão julgador** → conferir que o combo **Cargo
   judicial** passa a listar os gabinetes daquele OJ → selecionar um cargo → **Pesquisar**
   → a lista deve restringir aos processos daquele gabinete.
3. Trocar o Órgão julgador → confirmar que o Cargo judicial é **resetado** (via
   `a:support`/`onChangeOrgaoJulgadorFiltro`).
4. **Aba Expedientes**: repetir o mesmo fluxo (combo "Cargo judicial" ao lado de
   Prioridade) → pesquisar expedientes de um gabinete específico.
5. **Limpar** → confirmar que o cargo é zerado junto com os demais filtros.
6. (Regra de caixa) Configurar uma subcaixa usando o cargo judicial como critério e rodar
   a distribuição automática (`distribuirUtilizandoFiltro`) → os expedientes/processos do
   gabinete devem ser direcionados à subcaixa.

---

## Observações de Processo

- Nenhum commit/push foi realizado — as alterações ficam no working tree para revisão e
  commit manual pelo desenvolvedor (regra `git-regras`).
- Alternativa de design em aberto (confirmar com a Defensoria se necessário): hoje o combo
  de cargo **depende** da seleção prévia do órgão julgador. Se preferirem filtrar por cargo
  sem escolher o OJ antes, trocar `getCargosOrgaoJulgador()` por uma listagem global de
  cargos.
