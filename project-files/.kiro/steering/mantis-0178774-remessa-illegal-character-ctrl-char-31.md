---
inclusion: manual
---

# Mantis 0178774 - [ERRO] Remessa para Instância Superior (PJe 1G): "Unmarshalling Error: Illegal character ((CTRL-CHAR, code 31))"

## Mantis

**0178774** - [ERRO] REMESSA INST SUPERIOR - PJE 1G -
"Unmarshalling Error: Illegal character ((CTRL-CHAR, code 31)) at [row,col {unknown-source}]".

---

## Reclamação

Ao tentar **remeter um processo do 1º grau para o 2º grau** (intercomunicação MNI, SOAP
versão 2.2.2), a operação falha com o erro:

```
Unmarshalling Error: Illegal character ((CTRL-CHAR, code 31)) at [row,col {unknown-source}]: [1,159644]
Unmarshalling Error: Illegal character ((CTRL-CHAR, code 31)) at [row,col {unknown-source}]: [1,159644].
```

- **Processo do caso real:** `0104412-13.2021.8.17.2001`
- **WSDL de destino (homologação):** `https://teste-pje.app.tjpe.gov.br/t02-2g/intercomunicacao?wsdl`

### Observação sobre a posição no erro

O número entre colchetes (`[1,159644]`, e em outra execução `[1,1511679]`) é a **posição
(linha, coluna) dentro do XML** onde o parser encontrou o caractere inválido — não é um
"limite de tamanho" de campo. A coluna é enorme porque o envelope SOAP inteiro é
serializado em **uma única linha**. O fato de a coluna **variar entre execuções** é uma
pista importante: indica que o caractere problemático está em um **metadado de documento
repetido em vários documentos** (cuja posição no XML depende da ordem/conjunto do lote), e
**não** em um único conteúdo gigante.

---

## Trecho capturado em log

```
2025-12-04 13:54:05,831 INFO  [org.apache.cxf.wsdl.service.factory.ReflectionServiceFactoryBean] (default task-172) Creating Service {http://www.cnj.jus.br/servico-intercomunicacao-2.2.2/}IntercomunicacaoService from WSDL: https://teste-pje.app.tjpe.gov.br/t02-2g/intercomunicacao?wsdl
2025-12-04 13:54:05,917 ERROR [stderr] (default task-172) javax.xml.ws.soap.SOAPFaultException: Unmarshalling Error: Illegal character ((CTRL-CHAR, code 31))
2025-12-04 13:54:05,917 ERROR [stderr] (default task-172)  at [row,col {unknown-source}]: [1,1511679]
2025-12-04 13:54:05,917 ERROR [stderr] (default task-172)  at org.apache.cxf.jaxws.JaxWsClientProxy.invoke(JaxWsClientProxy.java:161)
2025-12-04 13:54:05,917 ERROR [stderr] (default task-172)  at com.sun.proxy.$Proxy310.entregarManifestacaoProcessual(Unknown Source)
2025-12-04 13:54:05,917 ERROR [stderr] (default task-172)  at br.jus.cnj.pje.intercomunicacao.service.MNIMediatorService222.entregarManifestacaoProcessual(MNIMediatorService222.java:74)
```

---

## O que significa o erro

A mensagem **não é de limite de tamanho** — é de **caractere inválido para XML**:

| Trecho | Significado |
|---|---|
| `Illegal character ((CTRL-CHAR, code 31))` | Caractere de controle `code 31` = `0x1F` (Unit Separator, US) |
| `at [row,col ...]: [1,159644]` | Linha 1, coluna 159644 do XML serializado (onde o parser abortou) |

O XML 1.0 **não permite** caracteres de controle, exceto tab (`0x09`), LF (`0x0A`) e CR
(`0x0D`). Qualquer byte em `0x00–0x08`, `0x0B`, `0x0C` ou `0x0E–0x1F` é proibido. O PJe
monta o envelope da `entregarManifestacaoProcessual` injetando texto vindo direto das
entidades do banco **sem remover esses caracteres**, então o 0x1F "sujo" vai íntegro para o
XML e estoura no unmarshalling do lado do destinatário (ou do (de)serializador).

---

## Causa Raiz (confirmada por consulta ao banco)

O caractere `0x1F` estava na **descrição de um documento** do processo — coluna
`client.tb_processo_documento.ds_processo_documento`, **não** no conteúdo HTML do modelo
(`ds_modelo_documento`), como se poderia supor inicialmente.

### Como foi localizado

A primeira hipótese (conteúdo HTML do modelo) foi **descartada**: a consulta filtrando
`ds_modelo_documento` por caracteres de controle **não retornou nada**.

```sql
-- NÃO retornou linhas: o 0x1F não está no conteúdo do modelo
SELECT pd.id_processo_documento, pd_bin.id_processo_documento_bin, pd_bin.ds_modelo_documento
FROM   tb_processo_documento pd
JOIN   tb_processo_documento_bin pd_bin ON pd_bin.id_processo_documento_bin = pd.id_processo_documento_bin
JOIN   tb_processo_trf ptf ON ptf.id_processo_trf = pd.id_processo
JOIN   tb_processo p       ON p.id_processo = ptf.id_processo_trf
WHERE  p.nr_processo = '0104412-13.2021.8.17.2001'
AND    pd_bin.ds_modelo_documento ~ '[\x00-\x08\x0B\x0C\x0E-\x1F]';
```

Ampliando a busca para os demais campos de texto do documento, o culpado apareceu:

```sql
SELECT pd.id_processo_documento,
       pd_bin.id_processo_documento_bin,
       pd.ds_processo_documento,
       pd_bin.nm_arquivo,
       CASE WHEN pd.ds_processo_documento    ~ '[\x00-\x08\x0B\x0C\x0E-\x1F]' THEN 'DESCRICAO' END     AS tem_ctrl_descricao,
       CASE WHEN pd_bin.nm_arquivo           ~ '[\x00-\x08\x0B\x0C\x0E-\x1F]' THEN 'NOME_ARQUIVO' END  AS tem_ctrl_nmarquivo,
       CASE WHEN pd_bin.ds_modelo_documento  ~ '[\x00-\x08\x0B\x0C\x0E-\x1F]' THEN 'MODELO' END        AS tem_ctrl_modelo
FROM   tb_processo_documento pd
JOIN   tb_processo_documento_bin pd_bin ON pd_bin.id_processo_documento_bin = pd.id_processo_documento_bin
JOIN   tb_processo_trf ptf ON ptf.id_processo_trf = pd.id_processo
JOIN   tb_processo p       ON p.id_processo = ptf.id_processo_trf
WHERE  p.nr_processo = '0104412-13.2021.8.17.2001'
AND   (pd.ds_processo_documento    ~ '[\x00-\x08\x0B\x0C\x0E-\x1F]'
    OR pd_bin.nm_arquivo           ~ '[\x00-\x08\x0B\x0C\x0E-\x1F]'
    OR pd_bin.ds_modelo_documento  ~ '[\x00-\x08\x0B\x0C\x0E-\x1F]');
```

**Resultado (único registro contaminado):**

| id_processo_documento | id_processo_documento_bin | ds_processo_documento | nm_arquivo | campo contaminado |
|---|---|---|---|---|
| **219280384** | 213417420 | `CLAUDIO  - PETICAO DE MANIFESTAÇÃO AUTORAL` | documento ficticio 2.pdf | **DESCRICAO** (`ds_processo_documento`) |

No valor `CLAUDIO  - PETICAO...` há o que **parece** um espaço duplo entre "CLAUDIO" e "-";
um desses "espaços" é na verdade o `0x1F` oculto.

### Esclarecimento sobre as barras invertidas nas descrições

Vários documentos do processo têm descrições como `Certidão\Certidão (Outras)` ou
`Despacho\Intimação\Intimação (Outros)`. Chegou-se a suspeitar que o `\` fosse um caractere
de controle disfarçado. A consulta abaixo **descartou** essa hipótese:

```sql
SELECT id_processo_documento,
       ds_processo_documento,
       ascii(substring(ds_processo_documento from position('Certidão' in ds_processo_documento) + length('Certidão') for 1)) AS codigo_separador
FROM   tb_processo_documento
WHERE  id_processo_documento = 123775701;  -- "Certidão\Certidão (Outras)"
-- codigo_separador = 92  → é a barra invertida normal (\), caractere legítimo
```

O separador é o caractere **92** (`\`, barra invertida comum) — legítimo e **sem relação**
com o erro. O **único** registro realmente contaminado é o documento **219280384**.

---

## Onde o campo entra no XML (código)

Na montagem do envelope da remessa, a descrição do documento é serializada como **texto de
elemento XML** (não base64) em:

`pje-web/src/main/java/br/jus/cnj/pje/intercomunicacao/v222/converter/ProcessoDocumentoParaDocumentoConverter.java`

```java
// dentro de converter(ProcessoDocumento, ...)
documento.setDescricao(processoDocumento.getProcessoDocumento());  // ds_processo_documento → <descricao> no XML
```

Como o conteúdo vai como texto de elemento, o `0x1F` embutido torna o XML malformado e o
parser do destinatário lança o `Unmarshalling Error`.

### Fluxo de montagem (resumo)

```
MNIMediatorService222.entregarManifestacaoProcessual (MNIMediatorService222.java:74)
  └── ManifestacaoProcessualRequisicaoDTOConverter.converter
        └── IntercomunicacaoUtil.montarManifestacaoProcessual
              └── montarDocumentos → processarDocumentos
                    └── ProcessoDocumentoParaDocumentoConverter.converter
                          └── documento.setDescricao(doc.getProcessoDocumento())  ← 0x1F entra aqui
  └── intercomunicacao.entregarManifestacaoProcessual(requisicaoMNI)  ← serializa/envia SOAP → erro no unmarshalling
```

> **Importante:** em **nenhum ponto** do fluxo de remessa MNI (nem v222 nem v223) existe
> sanitização de caracteres de controle inválidos de XML. Além da descrição, outros campos
> de texto livre do corpo (nome do arquivo, nome do criador, textos de movimento/evento,
> nomes de partes, conteúdo de modelo HTML) estão igualmente desprotegidos e poderiam
> disparar o mesmo erro se contivessem um 0x1F.

---

## Diagnóstico fino (confirmar a posição do 0x1F)

```sql
SELECT id_processo_documento,
       position(E'\x1F' in ds_processo_documento) AS pos_0x1F,
       ds_processo_documento
FROM   tb_processo_documento
WHERE  id_processo_documento = 219280384;
```

Se `pos_0x1F` vier > 0, confirma a presença (e a posição) do Unit Separator na descrição.

---

## Solução

### A) Correção de dado (destrava o processo imediatamente)

Remover o(s) caractere(s) de controle da descrição do documento afetado. **Executar dentro
de transação e conferir com o SELECT antes.**

```sql
UPDATE tb_processo_documento
SET    ds_processo_documento = regexp_replace(ds_processo_documento, '[\x00-\x08\x0B\x0C\x0E-\x1F]', '', 'g')
WHERE  id_processo_documento = 219280384;
```

Após a limpeza, a remessa do processo `0104412-13.2021.8.17.2001` deve concluir
normalmente.

#### Varredura opcional (demais documentos do processo / base)

Para localizar outros registros com o mesmo problema antes de remeter:

```sql
-- por processo
SELECT pd.id_processo_documento, pd.ds_processo_documento
FROM   tb_processo_documento pd
JOIN   tb_processo_trf ptf ON ptf.id_processo_trf = pd.id_processo
JOIN   tb_processo p       ON p.id_processo = ptf.id_processo_trf
WHERE  p.nr_processo = '0104412-13.2021.8.17.2001'
AND    pd.ds_processo_documento ~ '[\x00-\x08\x0B\x0C\x0E-\x1F]';
```

### B) Correção de código (previne reincidência)

Como não há sanitização no fluxo de remessa, mesmo corrigindo o dado qualquer novo
documento com 0x1F em um campo de texto voltará a quebrar a remessa. A correção robusta é
remover os caracteres de controle inválidos de XML (preservando `\t`, `\n`, `\r`) **antes**
de montar o corpo. Regex de limpeza: `[\u0000-\u0008\u000B\u000C\u000E-\u001F]` → `""`.

Pontos sugeridos (em ordem de prioridade), replicando em **v222 e v223**:

1. `ProcessoDocumentoParaDocumentoConverter` — sanitizar a String antes de
   `documento.setDescricao(...)` (causa confirmada neste mantis).
2. `ProcessoDocumentoParaDocumentoConverter.obterConteudoModeloDocumento` — limpar o
   `modeloDocumento` antes do `getBytes` (conteúdo HTML).
3. `IntercomunicacaoUtil.processarManifestacao` — sanitizar os `Parametro` de texto livre
   (nome do documento, nome do arquivo, criador, usuário de juntada, número do documento).
4. Textos de movimento/evento e nomes de partes (converters correspondentes).

O ideal é centralizar num utilitário de sanitização reutilizável (hoje inexistente no
projeto) e aplicá-lo em todos esses pontos.

> **Recomendação:** aplicar **A** (destrava o caso agora) **e B** (evita reincidência).

### Atenção ao encoding ao editar o código

Os arquivos `.java` do fluxo (incluindo `IntercomunicacaoService.java`) são **ISO-8859-1**
(ver `editar-arquivos-iso8859.md` / `git-regras.md`). Editar via ferramenta padrão corrompe
os acentos. Usar programa Java auxiliar com `Charset.forName("ISO-8859-1")` e validar 0
ocorrências de bytes `EF BF BD` após a edição.

---

## Arquivos de Referência

| Arquivo | Papel |
|---|---|
| `pje-web/.../intercomunicacao/service/MNIMediatorService222.java` | Ponto citado no log (`entregarManifestacaoProcessual`, linha 74); converte DTO→bean e dispara o envio SOAP onde o erro ocorre |
| `pje-web/.../intercomunicacao/v222/converter/ManifestacaoProcessualRequisicaoDTOConverter.java` | Delega para `IntercomunicacaoUtil.montarManifestacaoProcessual` (sem sanitização) |
| `pje-web/.../intercomunicacao/v222/util/IntercomunicacaoUtil.java` | Monta o corpo: documentos, movimentos e `Parametro` de texto livre — sem sanitização |
| `pje-web/.../intercomunicacao/v222/converter/ProcessoDocumentoParaDocumentoConverter.java` | `documento.setDescricao(...)` — serializa a descrição (campo contaminado) como texto de elemento XML |
| `pje-web/.../cliente/util/ProjetoUtil.java` | `converterParaDataHandler` — embrulha o conteúdo em DataHandler, também sem limpeza |
| `client.tb_processo_documento` (`ds_processo_documento`) | **Origem do dado contaminado** (documento 219280384) |

---

## Observações de Processo

- A causa raiz é **dado** (um documento específico com 0x1F na descrição), não um bug de
  lógica — mas a **ausência de sanitização** no código é a causa sistêmica que permite a
  reincidência.
- Nenhum commit/push deve ser feito automaticamente — eventuais alterações de código ficam
  no working tree para revisão e commit manual (regra `git-regras.md`).
- Este mantis é correlato (mesmo sintoma `CTRL-CHAR code 31` na remessa MNI) ao material de
  análise do documento `0178474DOCUMENTOS - DOWNLOAD 0011424-74.2015.8.17.1130.md` e
  compartilha o fluxo descrito em `fix-duplicidade-documentos-intercomunicacao.md`.
