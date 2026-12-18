---
inclusion: manual
---

# 0179038: Assinatura de sentença sem minipac - Duplicando documento

> Documento de análise e **correção aplicada**. A implementação passou a assinar
> como deve ser feito, **sem criar um novo `ProcessoDocumento` apontando para o
> mesmo `ProcessoDocumentoBin`** (duplicação). A alteração foi feita no working
> tree (sem commit/push) no arquivo
> `pje-web/src/main/java/br/jus/cnj/pje/nucleo/service/AtoComunicacaoService.java`.

---

## Relato do chamado

Analisar o erro apresentado na hora do juiz assinar a sentença pela caneta e a
duplicação da sentença quando assina pelo botão (ambos **sem minipac**).

- Erro apresentado em **PROD (1G)** e **replicado em Testes**.

### Objetivo

Debugar e analisar o que está causando o erro e duplicando as sentenças quando o
magistrado assina.

### Teste / Procedimento

- Assinatura de sentença **sem minipac** com o **botão de assinar** → assinou
  corretamente, mas **DUPLICOU** a sentença.
- Assinatura de sentença **sem minipac** com a **canetinha** sem abrir para edição →
  **ERRO**. Só conseguiu abrir pelo botão assinar e **DUPLICOU** também.

---

## Sintoma observado no banco

Após assinar a sentença, surge um **segundo** `tb_processo_documento` apontando para o
**mesmo** `tb_processo_documento_bin` da sentença (documento novo com bin já existente),
sem os dados de auditoria próprios preenchidos.

```sql
-- documentos do processo com indicação de bin e data de juntada
SELECT id_processo_documento, id_processo_documento_bin,
       dt_juntada, dt_inclusao, id_jbpm_process_instance
FROM core.tb_processo_documento
WHERE id_processo = :idProcesso
ORDER BY id_processo_documento;

-- varrer duplicados: mais de 1 documento ativo apontando para o mesmo bin
SELECT pd.id_processo_documento_bin, count(*) qtd,
       string_agg(pd.id_processo_documento::text, ', ' ORDER BY pd.id_processo_documento) ids
FROM core.tb_processo_documento pd
WHERE pd.id_processo = :idProcesso AND pd.in_ativo = true
GROUP BY pd.id_processo_documento_bin HAVING count(*) > 1;
```

---

## Causa raiz

A duplicação nasce no método **`AtoComunicacaoService.criarAtosComunicacao(...)`**
(`pje-web/.../nucleo/service/AtoComunicacaoService.java`), no bloco
`if(isProcDocExistente)` (~linha 3438). O código **sempre** criava uma cópia do
documento principal reaproveitando o mesmo bin:

```java
// ANTES
ProcessoDocumento processoDocumentoAto = documentoPrincipal;

if(isProcDocExistente){
    processoDocumentoAto = copiaDocumento(documentoPrincipal);                      // doc novo + MESMO bin
    processoDocumentoAto.setDataJuntada(processoDocumentoAto.getDataInclusao());
    processoDocumentoAto.setIdJbpmTask(TaskInstance.instance() != null? TaskInstance.instance().getId(): null);
    processoDocumentoAto.setExclusivoAtividadeEspecifica((TaskInstance.instance() != null));
}
```

E `copiaDocumento(...)` (~linha 1398) cria um **novo** `ProcessoDocumento` reusando o bin
existente:

```java
public ProcessoDocumento copiaDocumento(ProcessoDocumento pdOriginal) throws PJeBusinessException {
    Date hoje = new Date();
    ProcessoDocumento novoPd = new ProcessoDocumento();                              // NOVO tb_processo_documento
    novoPd.setProcessoDocumento(pdOriginal.getProcessoDocumento());
    novoPd.setDataInclusao(hoje);
    novoPd.setProcessoDocumentoBin(pdOriginal.getProcessoDocumentoBin());            // REUSA o bin existente
    novoPd.setTipoProcessoDocumento(pdOriginal.getTipoProcessoDocumento());
    novoPd.setAtivo(pdOriginal.getAtivo());
    novoPd.setDocumentoSigiloso(pdOriginal.getDocumentoSigiloso());
    novoPd.setInstancia(pdOriginal.getInstancia());
    novoPd.setBloquearVisualizacao(pdOriginal.getBloquearVisualizacao());
    novoPd = processoDocumentoManager.inserirProcessoDocumento(
                 novoPd, pdOriginal.getProcessoTrf(),
                 pdOriginal.getProcessoDocumentoBin());                              // passa o MESMO bin
    return novoPd;
}
```

No `ProcessoDocumentoManager.inserirProcessoDocumento(...)` (~linha 199), como o bin já
tem id, ele **não** cria bin novo — grava apenas um novo documento ligado ao bin
existente:

```java
if (pdb.getIdProcessoDocumentoBin() == null) {  // bin já tem id -> NÃO cria bin novo
    em.persist(pdb);
}
persist(pd); flush();                            // grava NOVO documento ligado ao bin existente
```

### Por que atinge a assinatura "sem minipac"

O ramo `isProcDocExistente == true` é alimentado pelo caminho do **MiniPac**, que é
disparado na finalização/assinatura do documento mesmo quando não há destinatários
escolhidos na tela (sem minipac):

```
assinar sentença (botão / caneta na tarefa jBPM)
  → DocumentoJudicialService.finalizaDocumento(filtro)      [~linha 909]
      (assinado && idTaskInstance != null)
      → MiniPacService.processarMiniPac(processo, pd, true)  [duplicarDocumento = true]
        → AtoComunicacaoService.criarAtosComunicacao(..., isProcDocExistente = true)
          → copiaDocumento(documentoPrincipal)               [doc novo + bin existente = DUPLICAÇÃO]
```

Todos os chamadores de `processarMiniPac` passam `true` (FluxoService ~436,
DocumentoJudicialService ~909, MiniPacImpl, MiniPacAction), então na assinatura o
`isProcDocExistente` chega sempre `true` e a cópia era criada mesmo quando o documento
da sentença **já estava persistido e assinado** — gerando o documento duplicado.

> Os outros dois chamadores de `criarAtosComunicacao` passam `false`
> (`AtividadesLoteAction` e `ComunicacaoProcessualAction`/CDA), então a mudança aqui só
> afeta o cenário da assinatura (MiniPac).

### Observação sobre a "canetinha" (ERRO ao assinar sem abrir para edição)

O relato de erro ao assinar pela caneta sem abrir o documento para edição está no mesmo
caminho de finalização/assinatura que leva ao `processarMiniPac`. Com o documento já
persistido e assinado, a criação da cópia (doc novo apontando para bin existente, sem os
dados próprios de auditoria) é o comportamento problemático comum aos dois gatilhos
(botão e caneta). A correção abaixo elimina a criação do documento duplicado nos dois
casos, pois ambos convergem no mesmo ramo `isProcDocExistente` de `criarAtosComunicacao`.

---

## Correção aplicada

Arquivo: `pje-web/src/main/java/br/jus/cnj/pje/nucleo/service/AtoComunicacaoService.java`,
método `criarAtosComunicacao`, bloco `if(isProcDocExistente)` (~linha 3438).

Estratégia: **validar se o documento principal já é um documento existente/persistido**
(mesmo objeto já assinado). Se **for**, reutiliza o próprio documento (deixa o documento
assinado como está, **sem** criar novo documento/bin). Se **não for** (documento
novo/transiente), mantém o comportamento anterior de criar a cópia.

Critério: `documentoPrincipal.getIdProcessoDocumento() > 0`. Como
`getIdProcessoDocumento()` é `long` primitivo, um documento ainda não persistido vale
`0`; um documento já gravado/assinado (a sentença) vale `> 0`.

```java
// DEPOIS
ProcessoDocumento processoDocumentoAto = documentoPrincipal;

if(isProcDocExistente){
    boolean documentoJaExistente = documentoPrincipal != null && documentoPrincipal.getIdProcessoDocumento() > 0;
    if(documentoJaExistente){
        // Documento ja persistido/assinado: reutiliza o proprio documento, sem duplicar documento/bin.
        processoDocumentoAto = documentoPrincipal;
        if(processoDocumentoAto.getDataJuntada() == null){
            processoDocumentoAto.setDataJuntada(processoDocumentoAto.getDataInclusao());
        }
        if(processoDocumentoAto.getIdJbpmTask() == null && TaskInstance.instance() != null){
            processoDocumentoAto.setIdJbpmTask(TaskInstance.instance().getId());
        }
    } else {
        // Documento novo/transiente: cria uma copia (comportamento anterior).
        processoDocumentoAto = copiaDocumento(documentoPrincipal);
        processoDocumentoAto.setDataJuntada(processoDocumentoAto.getDataInclusao());
        processoDocumentoAto.setIdJbpmTask(TaskInstance.instance() != null? TaskInstance.instance().getId(): null);
        processoDocumentoAto.setExclusivoAtividadeEspecifica((TaskInstance.instance() != null));
    }
}
```

### Comportamento por cenário

| Cenário | `getIdProcessoDocumento()` | Resultado |
|---|---|---|
| Sentença **já assinada/persistida** (botão ou caneta, sem minipac) | `> 0` | Reutiliza o próprio documento. **Não duplica** doc/bin. Deixa o documento assinado como está. Só completa `dataJuntada`/`idJbpmTask` se vazios |
| Documento **novo/transiente** | `0` | Cria a cópia (comportamento anterior preservado) |

### Decisões de projeto

- A correção ficou **contida** no ramo `isProcDocExistente` de `criarAtosComunicacao`
  (alimentado só pelo MiniPac/assinatura). **Não** alterou `copiaDocumento`, que é usado
  por outros 2 fluxos (intimação eletrônica ~linha 2456 e publicação de decisão
  ~linha 3860).
- No caminho de reutilização, **não** é aplicado `setExclusivoAtividadeEspecifica(true)`
  no documento original, para não alterar a visibilidade da sentença nos autos. Essa flag
  continua sendo setada apenas no caminho da cópia (documento novo/transiente).
- `dataJuntada` e `idJbpmTask` só são preenchidos se estiverem vazios — sem sobrescrever
  dados já definidos pela assinatura (`DocumentoJudicialService.finalizaDocumento` →
  `preencherDocumento`/`registrarJuntadaDocumento`, que já preenchem auditoria/juntada no
  documento da sentença). Assim, "assina preenchendo os dados normalmente".

### Ponto a validar em teste ponta a ponta

No caminho de reutilização, o `ProcessoExpediente` fica com `processoDocumento` **e**
`processoDocumentoVinculadoExpediente` apontando para o mesmo documento (a sentença) —
pois `criarProcessoExpediente` seta `pe.setProcessoDocumentoVinculadoExpediente(documentoPrincipal)`
quando `isProcDocExistente`. É o esperado, mas convém validar o fluxo "Confirmar Sentença"
ponta a ponta caso algum consumidor assuma `processoDocumento != processoDocumentoVinculadoExpediente`.

---

## Arquivos de referência

| Arquivo | Papel |
|---|---|
| `pje-web/.../nucleo/service/AtoComunicacaoService.java` | **Alterado** — `criarAtosComunicacao` (bloco `isProcDocExistente`, ~3438); `copiaDocumento` (~1398) |
| `pje-web/.../nucleo/service/MiniPacService.java` | `processarMiniPac(..., duplicarDocumento=true)` → chama `criarAtosComunicacao(..., true)` (~74) |
| `pje-web/.../nucleo/manager/DocumentoJudicialService.java` | `finalizaDocumento` (~888/909) dispara `processarMiniPac` na assinatura |
| `pje-web/.../nucleo/service/FluxoService.java` | `processarMiniPac(pi, ti, isAssinatura)` (~424/436) — caminho de assinatura por movimentação de fluxo |
| `pje-web/.../nucleo/manager/ProcessoDocumentoManager.java` | `inserirProcessoDocumento` (~199) — não cria bin novo quando o bin já tem id |
| `pje-comum/.../entidades/ProcessoDocumento.java` | `getIdProcessoDocumento()` (`long`), `getDataJuntada()`, `getIdJbpmTask()` |
| `pje-comum/.../entidades/ProcessoDocumentoExpediente.java` | Vínculo documento ↔ expediente (`tb_proc_doc_expediente`, sem unique em `id_processo_documento`) |

---

## Observações de processo

- Encoding dos `.java` do PJe é **ISO-8859-1** (CRLF). A edição foi feita via programa
  Java auxiliar com `Charset.forName("ISO-8859-1")`, verificando **0** ocorrências de
  bytes de corrupção (`EF BF BD`) e diff enxuto (apenas o bloco alterado) — conforme
  `editar-arquivos-iso8859.md` e `git-regras.md`. A primeira tentativa via ferramenta de
  edição de texto reescreveu o arquivo em UTF-8 e corrompeu os acentos; foi revertida com
  `git checkout HEAD -- <arquivo>` e refeita pelo programa Java.
- Compilação dos getters usados confirmada: `getIdJbpmTask()` (retorna `Long`) e
  `getDataJuntada()` (retorna `Date`) existem na entidade `ProcessoDocumento`.
- Nenhum commit/push foi realizado — a alteração ficou no working tree para revisão e
  commit manual pelo desenvolvedor.

---

## Relação com outros documentos de steering

- `comparacao-branches-incluirNovoFluxoAssincrono-sentenca.md`: investigou a mesma
  tarefa ("Confirmar Sentença") e provou que o reaproveitamento de bin em
  `AtoComunicacaoService.copiaDocumento` (acionado por `criarAtosComunicacao` com
  `isProcDocExistente=true`) é **pré-existente** nas branches 12.221/23.238/17.229, e que
  o fluxo assíncrono (`incluirNovoFluxoAssincrono`) apenas **expõe** o documento que
  reaproveita o bin — não o cria. **Este documento (0179038)** trata da **correção** desse
  reaproveitamento no cenário de assinatura **sem minipac**.
- `duplicacao-sentenca-confirmar-sentenca.md`: outra investigação de duplicação na mesma
  tarefa, por caminho distinto (dois caminhos de finalização em
  `DocumentoJudicialService.finalizaDocumento`).
