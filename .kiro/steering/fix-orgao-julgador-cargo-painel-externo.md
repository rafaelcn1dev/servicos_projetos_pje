---
inclusion: manual
---
# Fix: Órgão Julgador/Cargo não exibido no Painel Externo (abaExpedientes)

## Problema

No painel do usuário externo (advogado/procurador), a aba de expedientes (`abaExpedientes.xhtml`) exibe o nome do processo judicial com o órgão julgador e o cargo do magistrado. O campo de cargo (`orgaoJulgadorCargo`) estava sempre vazio na tela, mesmo com dados corretos no banco.

### Sintoma

```xhtml
<!-- abaExpedientes.xhtml -->
<h:outputText value=" - #{exp.processoJudicial.consultaProcessoTrf.orgaoJulgadorCargo}"
    rendered="#{not empty exp.processoJudicial.consultaProcessoTrf.orgaoJulgadorCargo}"/>
```

O `rendered` era sempre `false` porque `orgaoJulgadorCargo` chegava `null` no objeto Java.

---

## Causa Raiz

A query nativa em `ProcessoParteExpedienteDAO.getExpedientesPainelExterno()` **não selecionava** as colunas `ptf.id_orgao_julgador_cargo` e `ptf.ds_orgao_julgador_cargo` da tabela `tb_cabecalho_processo`.

O `ProcessoParteExpedienteTransform` monta o objeto `ConsultaProcessoTrfSemFiltro` mapeando **índices posicionais** do array de resultado da query nativa. Como as colunas não estavam no SELECT, os campos nunca eram populados.

### Cadeia de chamadas

```
abaExpedientes.xhtml
    #{exp.processoJudicial.consultaProcessoTrf.orgaoJulgadorCargo}
        ProcessoParteExpediente.processoJudicial
            ConsultaProcessoTrfSemFiltro.orgaoJulgadorCargo  ← sempre null
                ↑ populado por ProcessoParteExpedienteTransform
                    ↑ resultado de ProcessoParteExpedienteDAO.getExpedientesPainelExterno()
                        ↑ query nativa sem as colunas id/ds_orgao_julgador_cargo
```

### Por que o banco estava correto

A tabela `tb_cabecalho_processo` é mantida por triggers (`fn_ins_proc_trf_cabec_proc` e `fn_alt_proc_trf_cabec_proc`) que populam `ds_orgao_julgador_cargo` automaticamente a cada INSERT/UPDATE em `tb_processo_trf`. O dado existia no banco — o problema era exclusivamente na query Java.

---

## Arquivos Modificados

### 1. `ProcessoParteExpedienteDAO.java`

**Pacote:** `br.jus.cnj.pje.business.dao`

**Linha 2322** — adicionadas as duas colunas ao final do bloco SELECT da query nativa:

```java
// ANTES: linha não existia
// DEPOIS:
query.append(", ptf.id_orgao_julgador_cargo, ptf.ds_orgao_julgador_cargo ");
```

As colunas foram adicionadas **ao final** do SELECT (após `ppe.in_enviado_domicilio`) para não deslocar os índices posicionais já existentes (0 a 61).

### 2. `ProcessoParteExpedienteTransform.java`

**Pacote:** `br.jus.cnj.pje.business.dao.transform`

**Linhas 289-290** — mapeamento dos novos índices posicionais para os campos do objeto:

```java
// ANTES: último mapeamento era objeto[61]
ppe.setEnviadoDomicilio((Boolean) objeto[61]);

// DEPOIS: adicionados após objeto[61]
cpt.setIdOrgaoJulgadorCargo((Integer) objeto[62]);
cpt.setOrgaoJulgadorCargo((String) objeto[63]);
```

---

## Entidades Envolvidas (sem alteração)

| Entidade | Campo | Coluna | Status |
|---|---|---|---|
| `ConsultaProcessoTrfSemFiltro` | `orgaoJulgadorCargo` | `ds_orgao_julgador_cargo` | Já existia, correto |
| `ConsultaProcessoTrfSemFiltro` | `idOrgaoJulgadorCargo` | `id_orgao_julgador_cargo` | Já existia, correto |
| `ProcessoTrf` | `consultaProcessoTrf` | FK `id_processo_trf` | Já existia, correto |

---

## Estratégia do Fix

Colunas adicionadas **ao final** do SELECT (índices 62 e 63) em vez de no meio da query. Isso evitou renumerar os 62 índices posicionais já existentes no Transform, reduzindo o risco de regressão.

---

## Observações

- Arquivos em encoding **ISO-8859-1** — edição feita via programa Java temporário (`FixOrgaoJulgadorCargo.java`) para preservar o encoding.
- Nenhuma migração de banco necessária — a coluna `ds_orgao_julgador_cargo` já existe em `tb_cabecalho_processo` e é populada pelos triggers existentes.
- O fix afeta apenas o painel do usuário externo (advogado/procurador). O painel interno (servidor/magistrado) usa query diferente e não foi impactado.
