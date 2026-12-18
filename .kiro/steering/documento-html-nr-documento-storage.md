---
inclusion: auto
name: pje-documento-html-storage
description: Quando nr_documento_storage e gravado para documentos HTML (JCR)
---
# Gravação do `nr_documento_storage` para Documentos HTML

## Visão Geral

O campo `nr_documento_storage` da tabela `core.tb_processo_documento_bin` armazena a referência (OID) do conteúdo do documento no JCR Storage. Para documentos do tipo HTML (campo `ds_modelo_documento` preenchido), esse campo **só é gravado no momento da assinatura**, não na criação ou edição.

---

## Tabelas Envolvidas

| Tabela | Campo | Descrição |
|---|---|---|
| `core.tb_processo_documento_bin` | `ds_modelo_documento` | Conteúdo HTML do documento (ex: `<p>Segue Petição em Anexo.</p>`) |
| `core.tb_processo_documento_bin` | `nr_documento_storage` | OID/referência do arquivo no JCR Storage — preenchido na assinatura |
| `core.tb_processo_documento_bin` | `in_binario` | `false` para documentos HTML, `true` para PDFs/binários |
| `core.tb_processo_documento_bin` | `ds_extensao` | `text/html` para documentos HTML |

---

## Fluxo Completo: Criação → Edição → Assinatura

```
[1] Usuário cria/edita documento no editor (CKEditor / LibreOffice)
    │
    │  ds_modelo_documento = "<p>Segue Petição em Anexo.</p>"
    │  nr_documento_storage = NULL  ← ainda vazio
    │  in_binario = false
    │
    ▼
[2] DocumentoJudicialService.persist() salva o ProcessoDocumentoBin
    │  → ProcessoDocumentoBinManager.persist(pdb)
    │  → Apenas ds_modelo_documento é gravado no banco
    │  → nr_documento_storage permanece NULL
    │
    ▼
[3] Usuário assina o documento (PJe Office / Signer)
    │
    ▼
[4] DocumentoJudicialService.finalizaDocumento(filtro)
    │  → if (filtro.isUpdateBin())
    │       processoDocumentoBinManager.finalizaProcessoDocumentoBin(pdb, tpd, pessoa)
    │
    ▼
[5] ProcessoDocumentoBinManager.finalizaProcessoDocumentoBin()  ← PONTO CENTRAL
    │
    │  if (!pdb.isBinario()) {  ← documento HTML: isBinario = false
    │      pdb.setNumeroDocumentoStorage(
    │          documentoBinManager.persist(
    │              pdb.getModeloDocumento().getBytes(),  ← HTML como bytes
    │              "text/html"                           ← mime type
    │          )
    │      );
    │  }
    │
    │  → documentoBinManager.persist() envia o conteúdo ao JCR Storage
    │  → JCR retorna o OID (ex: "1234567890abcdef")
    │  → pdb.setNumeroDocumentoStorage("1234567890abcdef")
    │
    ▼
[6] Valida assinaturas e persiste o ProcessoDocumentoBin
    │  → nr_documento_storage gravado em tb_processo_documento_bin
    │  → ds_modelo_documento permanece no banco (redundância intencional)
```

---

## Ponto Central no Código

**Arquivo:** `ProcessoDocumentoBinManager.java` (linha 474)

```java
public ProcessoDocumentoBin finalizaProcessoDocumentoBin(
        ProcessoDocumentoBin pdb,
        TipoProcessoDocumento tpd,
        Pessoa... pessoas) throws PJeBusinessException {

    if (!pdb.isBinario()) {
        // Documento HTML: envia o conteúdo ao JCR e grava o OID
        pdb.setNumeroDocumentoStorage(
            documentoBinManager.persist(
                pdb.getModeloDocumento().getBytes(),
                "text/html"
            )
        );
    }
    // ... valida assinaturas, persiste
}
```

**Condição de entrada:** `pdb.isBinario() == false`
- Documentos HTML têm `in_binario = false` e `ds_modelo_documento` preenchido
- Documentos PDF/binários têm `in_binario = true` e `nr_documento_storage` preenchido desde o upload

---

## Quem Chama `finalizaProcessoDocumentoBin`

| Chamador | Arquivo | Contexto |
|---|---|---|
| `DocumentoJudicialService.finalizaDocumento()` | `DocumentoJudicialService.java:897` | Assinatura de documento no fluxo BPM (tarefa de assinar/minutar) |
| `PautaJulgamentoService` | `PautaJulgamentoService.java:1010` | Finalização de documento em pauta de julgamento (sessão colegiada) |
| `AtoComunicacaoService` | `AtoComunicacaoService.java:1422` | Geração de ato de comunicação (expediente/intimação) |

---

## Cadeia de Chamadas Detalhada (Fluxo BPM)

```
XHTML (tela de assinatura)
    │  #{documentoJudicialService.finalizaDocumento(filtro)}
    ▼
DocumentoJudicialService.finalizaDocumento(FinalizaDocumentoFiltroDto)
    │  → persist(pd, processo, updateBin, pessoa, localizacao, papel, true)
    │  → if (filtro.isUpdateBin())
    ▼
ProcessoDocumentoBinManager.finalizaProcessoDocumentoBin(pdb, tpd, pessoa)
    │  → if (!pdb.isBinario())
    │       documentoBinManager.persist(html.getBytes(), "text/html")
    │       pdb.setNumeroDocumentoStorage(oid)
    │  → limpaAssinaturasInvalidas(pdb)
    │  → acrescentaAssinatura(pdb, pessoa)
    │  → persist(pdb)  ← flush → UPDATE tb_processo_documento_bin
    ▼
JCR Storage (Tomcat porta 7080)
    │  Recebe o conteúdo HTML como bytes
    │  Retorna OID (nr_documento_storage)
```

---

## Outros Locais que Gravam `nr_documento_storage`

Além do fluxo HTML descrito acima, o campo também é gravado em outros cenários:

| Cenário | Classe | Mime Type |
|---|---|---|
| Upload de arquivo binário (PDF, DOC, etc.) | `AnexarDocumentos.java:407` | `application/octet-stream` |
| Upload via `AbstractProcessoDocumentoBinHome` | `AbstractProcessoDocumentoBinHome.java:134` | Tipo do arquivo |
| Intercomunicação MNI (remessa) | `IntercomunicacaoService.java` (v222/v223) | Tipo do documento recebido |
| Atualização de binário via REST | `ProcessoDocumentoBinManager.atualizaProcessoDocumentoBinBinarios()` | `application/octet-stream` |
| Geração de PDF de expediente | `AtoComunicacaoService.java:1419` | `application/pdf` |
| Contestação padrão | `ContestacaoPadraoDocumentoManager.java:70` | Tipo configurado |

---

## Estado do Documento por Fase

| Fase | `ds_modelo_documento` | `nr_documento_storage` | `in_binario` |
|---|---|---|---|
| Criação (novo documento) | `null` ou `""` | `null` | `false` |
| Edição no editor | HTML preenchido | `null` | `false` |
| Após assinatura | HTML preenchido | OID do JCR | `false` |
| Upload de PDF | `null` | OID do JCR | `true` |

---

## Verificação no Banco

### Documentos HTML sem `nr_documento_storage` (não assinados ainda)

```sql
SELECT
    pd.id_processo_documento,
    pd.ds_processo_documento,
    pb.id_processo_documento_bin,
    pb.ds_extensao,
    pb.nr_documento_storage,
    pb.in_binario,
    LEFT(pb.ds_modelo_documento, 100) AS modelo_resumo
FROM core.tb_processo_documento pd
JOIN core.tb_processo_documento_bin pb
    ON pd.id_processo_documento_bin = pb.id_processo_documento_bin
WHERE pd.id_processo = (
    SELECT p.id_processo FROM core.tb_processo p WHERE p.nr_processo = :npu
)
AND pd.in_ativo = true
AND pb.in_binario = false
AND pb.ds_modelo_documento IS NOT NULL
AND pb.ds_modelo_documento != ''
ORDER BY pd.id_processo_documento;
```

### Verificar se o `nr_documento_storage` foi gravado após assinatura

```sql
SELECT
    pb.id_processo_documento_bin,
    pb.nr_documento_storage,
    pb.ds_extensao,
    pb.dt_primeira_assinatura,
    (SELECT COUNT(*) FROM tb_proc_doc_bin_pess_assin a
     WHERE a.id_processo_documento_bin = pb.id_processo_documento_bin) AS qtd_assinaturas
FROM core.tb_processo_documento pd
JOIN core.tb_processo_documento_bin pb
    ON pd.id_processo_documento_bin = pb.id_processo_documento_bin
WHERE pd.id_processo = (
    SELECT p.id_processo FROM core.tb_processo p WHERE p.nr_processo = :npu
)
AND pd.in_ativo = true
AND pb.in_binario = false
ORDER BY pd.id_processo_documento;
```

---

## Comportamento Especial: `ds_modelo_documento` com HTML Encoded

O campo `ds_modelo_documento` armazena o HTML como texto puro, incluindo entidades HTML encoded. Exemplo:

```
<p>Segue Petição em Anexo.</p>
```

É armazenado como:

```
<p>Segue Peti&ccedil;&atilde;o em Anexo.</p>
```

Isso é comportamento normal do CKEditor — ele codifica caracteres especiais como entidades HTML. O conteúdo é enviado ao JCR exatamente como está em `ds_modelo_documento` (via `getBytes()`), sem decodificação prévia.

---

## Observações Importantes

1. **`nr_documento_storage` é NULL até a assinatura** — documentos HTML em elaboração não têm referência no JCR.

2. **Redundância intencional** — após a assinatura, o conteúdo existe em dois lugares:
   - `ds_modelo_documento` (banco de dados, texto)
   - JCR Storage (arquivo, referenciado por `nr_documento_storage`)

3. **`getBinaryData()` usa `nr_documento_storage`** — ao recuperar o binário para validação de assinatura, o sistema lê do JCR via `nr_documento_storage`. Se esse campo for NULL, a leitura falha.

4. **Documentos antigos** — documentos HTML assinados antes da implementação do JCR Storage podem ter `nr_documento_storage = NULL` mas `ds_modelo_documento` preenchido. Nesses casos, o sistema usa `ds_modelo_documento` diretamente.

5. **Encoding** — o conteúdo é enviado ao JCR com `getBytes()` sem charset explícito, usando o charset padrão da JVM (configurado como `UTF-8` via `-Dfile.encoding=UTF-8` no JBoss).

---

## Arquivos de Referência

| Arquivo | Responsabilidade |
|---|---|
| `ProcessoDocumentoBinManager.java` | Método `finalizaProcessoDocumentoBin()` — grava `nr_documento_storage` para HTML |
| `DocumentoJudicialService.java` | Orquestra o fluxo de finalização/assinatura de documentos |
| `DocumentoBinManager.java` | Persiste o conteúdo no JCR Storage e retorna o OID |
| `AtoComunicacaoService.java` | Grava `nr_documento_storage` para atos de comunicação (PDF) |
| `PautaJulgamentoService.java` | Grava `nr_documento_storage` em contexto de sessão de julgamento |
| `ProcessoDocumentoBin.java` (pje-comum) | Entidade JPA — mapeamento da tabela `tb_processo_documento_bin` |
