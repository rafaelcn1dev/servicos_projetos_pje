---
inclusion: manual
---
# Implementação: Combos de Motivo em Audiências

## Resumo da Demanda

Substituir campos de texto livre (textarea) por combos (selectOneMenu) com motivos pré-cadastrados nas ações de audiência: **Realização**, **Não Realização**, **Redesignação** e **Cancelamento**. Quando o motivo selecionado for "Outros", exibir campo de texto obrigatório para detalhamento.

---

## Banco de Dados

### Tabela de motivos: `client.tb_detalhamento_audiencia`

| Coluna | Tipo | Descrição |
|---|---|---|
| `id_detalhamento_audiencia` | SERIAL | PK |
| `ds_detalhamento_audiencia` | VARCHAR(200) | Descrição do motivo |
| `in_tipo_detalhamento` | CHAR(1) | R = motivos de não realização/redesignação/cancelamento, A = motivos de não acordo |
| `in_ativo` | BOOL | Ativo/inativo |
| `ordem` | INTEGER | Ordem de exibição no combo (agrupamento) |

### Coluna nova: `client.tb_processo_audiencia.ds_motivo_outros`

| Coluna | Tipo | Descrição |
|---|---|---|
| `ds_motivo_outros` | VARCHAR(200) | Texto livre quando motivo = "Outros" |

### Query que popula os combos

```sql
SELECT * FROM client.tb_detalhamento_audiencia 
WHERE in_ativo = TRUE AND in_tipo_detalhamento = 'R' 
ORDER BY ordem, ds_detalhamento_audiencia
```

### Campo FK existente reutilizado

O campo `id_motivo_nao_realizacao` (FK para `tb_detalhamento_audiencia`) já existente em `tb_processo_audiencia` é usado nos 3 cenários (não realização, redesignação e cancelamento). **Não foram criadas colunas FK novas.**

### Campos antigos NÃO alterados

As colunas `ds_motivo` (texto de cancelamento/redesignação antigo) permanecem intocadas. O campo `ds_motivo_outros` é o único novo.

---

## Arquivos Modificados

### 1. `EtapaAudienciaEnum.java`
- Adicionado enum `N("Não Realização")`

### 2. `DetalhamentoAudiencia.java`
- Adicionado campo `ordem` (Integer) com `@Column(name = "ordem")`

### 3. `ProcessoAudiencia.java`
- Adicionado campo `dsMotivoOutros` (String) com `@Column(name = "ds_motivo_outros", length = 200)`

### 4. `ProcessoAudienciaHome.java`

**Método `iniciarEtapaAudiencia`:**
- Etapa `R`: pré-seta `statusAudienciaNoFluxo = F` (Realizada, fixo)
- Etapa `N`: pré-seta `statusAudienciaNoFluxo = N` (Não Realizada, fixo)
- Etapa `N` adicionada à condição que abre `acoesAudienciaTab`

**Método `iniciarEtapaRealizacaoAudiencia`:**
- Chama `validarNaoRealizacao()` antes de prosseguir

**Método `salasDisponiveisAudiencia`:**
- Chama `validarMotivoRedesignacao()` quando etapa = L

**Método `cancelarAudiencia`:**
- Chama `validarMotivoCancelamento()` quando etapa = C

**Método `getListMotivosNaoRealizacao`:**
- Query alterada para `ORDER BY o.ordem, o.descricao`

**Métodos novos:**
- `isEtapaRealizacaoFixa()`: retorna true se etapa é R ou N (desabilita radio)
- `isMotivoOutrosObrigatorio()`: verifica se motivo selecionado = "Outros"
- `validarNaoRealizacao()`: valida combo + campo "Outros" para não realização
- `validarMotivoRedesignacao()`: valida combo + campo "Outros" para redesignação
- `validarMotivoCancelamento()`: valida combo + campo "Outros" para cancelamento

### 5. `acaoProcessoAudiencia.xhtml`
- Adicionado link "Não Realização" chamando `iniciarEtapaAudiencia(row,'N')`

### 6. `informarDadosAudiencia.xhtml` (tela no fluxo)
- Radio button: adicionado `disabled="#{processoAudienciaHome.etapaRealizacaoFixa}"`
- Combo motivo: adicionado `a:support` com `reRender` para exibir campo "Outros"
- Adicionado `divMotivoOutros` com textarea para `dsMotivoOutros`

### 7. `manterAudiencia.xhtml` (tela fora do fluxo)
- `c:if` do bloco Realização: adicionado `or processoAudienciaHome.etapaAudiencia == 'N'`
- Radio button: adicionado `disabled="#{processoAudienciaHome.etapaRealizacaoFixa}"`
- Combo motivo não realização: adicionado `a:support` + `divMotivoOutrosNaoRealizacao`
- Seção cancelamento: textarea substituída por combo `motivoCancelamentoCombo` + `divMotivoOutrosCancelamento`
- Adicionados `<rich:messages>` para exibição das mensagens de validação

### 8. `processoAudienciaMarcacao.xhtml`
- Textarea "Motivo da Redesignação" substituída por combo `motivoRedesignacaoCombo` + `divMotivoOutrosRedesignacao`

### 9. Migrações SQL
- `PJE_2.11.2.1_007__DDL_ADICIONA_COLUNA_DS_MOTIVO_OUTROS_TB_PROCESSO_AUDIENCIA.sql`
  - Adiciona coluna `ds_motivo_outros VARCHAR(200)` em `client.tb_processo_audiencia`
- `PJE_2.11.2.1_008__DDL_ADICIONA_COLUNA_OUTROS_TB_DETALHAMENTO_AUDIENCIA.sql`
  - Adiciona coluna `ordem INTEGER` em `client.tb_detalhamento_audiencia`
  - **Motivo:** a entidade `DetalhamentoAudiencia.java` já tinha o campo `@Column(name = "ordem")` mapeado, mas a tabela foi criada originalmente pela migration `PJE_2.8.0.0_020` sem essa coluna. A ausência causava `SQLGrammarException: column detalhamen1_.ordem does not exist` ao carregar os combos de motivo.

---

## Padrão de Validação

**Regra:** Validação de obrigatoriedade dos combos de motivo é feita **nos métodos Java** (não no XHTML `required`), para garantir que as mensagens customizadas sejam exibidas:

```java
// Campos no XHTML: required="false"
// Validação no Java:
if (instance.getMotivoNaoRealizacao() == null) {
    FacesMessages.instance().add(Severity.ERROR, "O motivo da não realização...");
    return false;
}
if (isMotivoOutrosObrigatorio() && (instance.getDsMotivoOutros() == null || instance.getDsMotivoOutros().trim().isEmpty())) {
    FacesMessages.instance().add(Severity.ERROR, "O detalhamento do motivo 'Outros' deve ser informado.");
    return false;
}
```

**Razão:** Se usar `required="true"` no XHTML, o JSF valida na fase PROCESS_VALIDATIONS (antes de chamar o método Java) e exibe mensagem genérica "campo obrigatório" em vez da mensagem customizada.

---

## Padrão de Exibição Condicional (campo "Outros")

```xml
<wi:selectOneMenuEntity id="combo" value="#{bean.motivoNaoRealizacao}" ...>
    <a:support event="onchange"
        reRender="panelPai"
        ajaxSingle="true"
        limitToList="true"/>
</wi:selectOneMenuEntity>
<s:div id="divMotivoOutros">
    <wi:inputTextarea
        rendered="#{bean.motivoOutrosObrigatorio}"
        required="false"
        value="#{bean.instance.dsMotivoOutros}"/>
</s:div>
```

**Importante:** O `reRender` deve apontar para um container **sempre renderizado** (como `h:panelGroup` ou um `s:div` sem `rendered`). Se apontar para um div com `rendered="false"`, o AJAX não encontra o componente no DOM.

---

## Fluxo das Ações

```
[Realização]      → radio fixo "Realizada" → mesma tela atual → Próximo → documento
[Não Realização]  → radio fixo "Não Realizada" → combo motivo obrigatório → se "Outros": texto obrigatório → Próximo → documento
[Redesignação]    → combo motivo obrigatório → se "Outros": texto obrigatório → buscar horário → reservar
[Cancelamento]    → combo motivo obrigatório → se "Outros": texto obrigatório → confirmar
```

---

## Mensagens de Validação

| Cenário | Mensagem |
|---|---|
| Não Realização sem motivo | "O motivo da não realização da audiência deve ser informado." |
| Redesignação sem motivo | "O motivo da redesignação da audiência deve ser informado." |
| Cancelamento sem motivo | "O motivo do cancelamento da audiência deve ser informado." |
| Motivo "Outros" sem texto | "O detalhamento do motivo 'Outros' deve ser informado." |

---

## Observações

- O campo `ds_motivo` (texto livre antigo) **não foi removido** — permanece no banco e na entidade mas não é mais usado nas novas telas
- A mesma tabela `tb_detalhamento_audiencia` com `in_tipo_detalhamento = 'R'` alimenta os 3 combos
- A mesma coluna FK `id_motivo_nao_realizacao` armazena o motivo selecionado nos 3 cenários
- A coluna `ordem` em `tb_detalhamento_audiencia` permite agrupar motivos (ex: todas as "ausências" com mesma ordem) — adicionada via migration 008 pois estava ausente no banco (tabela criada na 2.8.0.0 sem essa coluna)
- Encoding dos XHTMLs é **ISO-8859-1** — alterações devem preservar esse encoding (usar Java para manipulação)
