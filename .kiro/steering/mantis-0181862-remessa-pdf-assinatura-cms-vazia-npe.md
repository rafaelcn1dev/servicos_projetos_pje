---
inclusion: manual
---
# Mantis 0181862 - Remessa 1G -> 2G: "Não foi possível recuperar a assinatura do documento ... Falha na leitura do documento PDF. Erro: null"

Status: em análise. Fase 1 (NPE) com causa identificada. Fase 2 (`Empty input`, após ajuste de dados em
17/12/2026) com causa provável confirmada em teste, falta corrigir o `ds_cert_chain` do documento 9976234.
Correção de código ainda não decidida nem aplicada.

## Fase 2 (17/12/2026): "Falha ao obter os dados do certificado do documento, erro Empty input"

Klinger ajustou os documentos sem `ds_assinatura`, com autorização de Rafael Caneca. Nova tentativa de remessa
em 17/12/2026 às 08:54 (anexos 70977 print, 70978 log 2G, 70979 log 1G) falhou com:

```
Falha ao obter os dados do certificado do documento, erro Empty input
```

Estado em produção 1G depois do ajuste:

| Documento | ds_assinatura | ds_cert_chain |
|---|---|---|
| 9191354 (id_processo_doc_bin_pessoa 9033922) | 36 caracteres, placeholder `<assinatura - chamado <#113218009#> ...` | cadeia real, 9672 caracteres |
| 9976234 (id_processo_doc_bin_pessoa 9810893) | 36 caracteres, mesmo placeholder | `bogusData` (9 caracteres) |

Stack no 2G (v222): `converter` (132) -> `obterColecaoSignatarios` (484) -> `processarNovoProcessoDocumentoBinPessoaAssinatura`
(616) -> `obterCertificadoDigital` (939). No 1G só aparece o repasse da exceção em `AbstractIntercomunicacaoHome.enviarProcesso`.

Por que mudou o erro:

1. Com `ds_assinatura` preenchido, `isDocumentoPossuiAssinatura` fica true. O ramo PAdES (que dava NPE) não roda mais
   e a assinatura do XML é usada.
2. `validarAssinatura` só exige `cadeiaCertificado` não vazia, então `bogusData` passa.
3. `obterCertificadoDigital` chama `DigitalSignatureUtils.getCodificacaoCertificado(certChain, true)`. Tudo que não
   começa com `-----BEGIN CERTIFICATE-----` vira PKI_PATH.
4. `PkiPathParaX509CertificateConverter.converter` faz `Base64.decodeBase64("bogusData")` (6 bytes de lixo) e chama
   `CertificateFactory.getInstance("X.509").generateCertPath(bais, "PkiPath")`. A exceção vira `CertificadoException(e.getMessage())`
   e depois `NegocioException("Falha ao obter os dados do certificado do documento, erro %s")`.

O "Empty input" não significa campo vazio. `bogusData` tem 9 caracteres e vira 6 bytes sem sentido na decodificação
base64. O JDK responde "Empty input" porque não encontra nenhum certificado nesses bytes.

Resumo para o usuário: o ajuste do Klinger eliminou o NPE e a remessa passou a falhar mais adiante. Com `ds_assinatura`
preenchido, o 2G usa a assinatura e a cadeia do XML. A cadeia `bogusData` do 9976234 não começa com
`-----BEGIN CERTIFICATE-----`, então é tratada como PKI_PATH e falha na decodificação. O 9976234 é a causa provável, mas
o log não identifica o documento. Nenhuma cadeia do processo está em PEM: 219 das 220 assinaturas são PKI_PATH base64 e 1
é `bogusData`.

Confirmação em teste: JDK 8 (`jdk8u232`), provider SUN (o BouncyCastle é adicionado no fim da lista, então não é usado),
`decodeBase64("bogusData")` + `generateCertPath(..., "PkiPath")` lança `java.security.cert.CertificateException: Empty input`.
Isso reproduz exatamente a mensagem do log. O teste usou só o valor `bogusData` isolado; não foi executado com os bytes
reais da cadeia do 9191354.

Ainda não confirmado:

- Qual documento falhou na tentativa de 17/12. O log não identifica. O `bogusData` do 9976234 é o suspeito.
- Se a cadeia do 9191354 decodifica como PKI_PATH. Pelo início (`MIIc...`) parece válida, mas não foi testada.
- O 1G pode ter enviado `bogusData` como `cadeiaCertificado` no XML sem converter. Não foi conferido o lado do 1G.

Query da fase 2 (entrada: NPU). Lista as assinaturas com `ds_assinatura` vazio ou placeholder e `ds_cert_chain`
vazio, `bogusData` ou curto. Em produção, no processo deste mantis, retorna os dois documentos (9191354 e 9976234).
Nenhuma cadeia do processo está em PEM (`-----BEGIN CERTIFICATE-----`): 219 estão em PKI_PATH base64 e 1 é `bogusData`.

```sql
SELECT pd.id_processo_documento, pd.ds_processo_documento, a.id_processo_doc_bin_pessoa, a.ds_nome_pessoa,
       a.ds_assinatura_cms,
       LENGTH(COALESCE(a.ds_assinatura,'')) AS tam_assin,
       CASE WHEN LENGTH(COALESCE(a.ds_assinatura,''))=0 THEN 'ds_assinatura VAZIA'
            WHEN a.ds_assinatura LIKE '<assinatura - chamado%' THEN 'placeholder'
            ELSE 'preenchida' END AS situacao_assinatura,
       LENGTH(COALESCE(a.ds_cert_chain,'')) AS tam_chain,
       CASE WHEN COALESCE(a.ds_cert_chain,'')='' THEN 'VAZIA'
            WHEN a.ds_cert_chain='bogusData' THEN 'bogusData'
            WHEN a.ds_cert_chain LIKE '-----BEGIN CERTIFICATE-----%' THEN 'PEM'
            WHEN LENGTH(a.ds_cert_chain)<100 THEN 'CURTA (suspeita)'
            ELSE 'PKI_PATH (base64)' END AS situacao_cert_chain
FROM core.tb_processo p
JOIN core.tb_processo_documento pd ON pd.id_processo = p.id_processo
JOIN core.tb_processo_documento_bin b ON b.id_processo_documento_bin = pd.id_processo_documento_bin
JOIN client.tb_proc_doc_bin_pess_assin a ON a.id_processo_documento_bin = b.id_processo_documento_bin
WHERE p.nr_processo = :npu
  AND (COALESCE(a.ds_assinatura,'') = ''
       OR a.ds_assinatura LIKE '<assinatura - chamado%'
       OR COALESCE(a.ds_cert_chain,'') = ''
       OR a.ds_cert_chain = 'bogusData'
       OR LENGTH(a.ds_cert_chain) < 100)
ORDER BY pd.id_processo_documento;
```

Próximos passos da fase 2:

1. Corrigir `ds_cert_chain` do 9976234 com uma cadeia real da mesma assinante (id_pessoa 102478), por exemplo
   reaproveitando a do 9191354 se o certificado for compatível. Combinar com Klinger e Rafael Caneca antes de qualquer
   ajuste em produção.
2. Antes de nova remessa, validar nos dois documentos que a cadeia decodifica como PKI_PATH. Essa validação é feita
   por quem ajusta o dado (suporte ou desenvolvedor); o PJe não a faz antes da remessa.
3. Em código, incluir o id/descrição do documento na mensagem de `obterCertificadoDigital` e tratar `bogusData`
   de forma explícita (a mensagem atual não identifica o documento).
4. Atenção: o placeholder em `ds_assinatura` faz a remessa tratar o documento como assinado por assinatura "real".
   Com `isRequisicaoDePJE` verdadeiro a validação criptográfica é pulada, mas confirmar o impacto no 2G.

## Problema

Processo `0020862-33.2015.8.17.2001` (12ª Vara Cível da Capital). Na tarefa "Remeter para instância
superior" a remessa falha em produção com:

```
Não foi possível recuperar a assinatura do documento 'AR CITAÇÃO/INTIMAÇÃO S. S. COSTA EXTINTORES LTDA'.
Falha na leitura do documento PDF. Erro: null
```

Tentativas conhecidas: 11/12/2026 às 10:36 e 15/12/2026 às 11:13 (mesmo erro nas duas).
Os logs do 1G e do 2G e o print estão anexos ao mantis (ids 70915, 70916, 70952, 70953, 70954; fase 2: 70977, 70978, 70979).
Cópias locais em `.kiro/tmp/mantis/181862/`.

## Causa (confirmada em log, código e banco)

Esta remessa passa pelo MNI 2.2.2 (`IntercomunicacaoSoapImpl.entregarManifestacaoProcessual`), com o
parâmetro `isPJE=true` e destino não externo. Nesse modo o binário não vai dentro do XML.

1. 1G: `IntercomunicacaoUtil` usa `converterParaRemessa`. Em
   `ProcessoDocumentoParaDocumentoConverter.carregarConteudoDocumentosRemessa`, documento binário
   fica com `conteudo = null`. O XML leva metadados, assinaturas cadastradas e `PARAM_STORAGE_ID`
   (`nr_documento_storage`), este último só com `isBaseBinariaUnificada()` ativo (não conferido em prod).
2. 2G: `DocumentoProcessualParaProcessoDocumentoBinConverter.converter` (v222 linha ~126) faz
   `bytes = ProjetoUtil.converterParaBytes(documento.getConteudo())`, que devolve `null`.
3. `obterColecaoSignatarios` só usa a assinatura do XML se `isDocumentoPossuiAssinatura` for true,
   o que exige `ds_assinatura` não vazio no primeiro item.
4. Sem isso e sendo PDF, cai no ramo PAdES: `extrairAssinaturasPAdES(null)` -> `lerArquivoPDF(null)`
   -> `new PdfReader(null)` -> NPE em `ArrayRandomAccessSource.<init>`.
5. O `catch (Exception)` converte o NPE em `NegocioException` com `getLocalizedMessage()` nulo,
   daí "Erro: null". A transação da entrega é abortada ("A entrega do processo ... falhou").

O 1G não registra nenhum erro de leitura de storage nesse horário. O usuário abre o documento
normalmente no PJe porque o binário existe no storage; a falha é só no 2G, que não o busca.

## Dados do caso (produção 1G)

Documentos do processo com assinatura CMS embutida e `ds_assinatura` vazio:

| id_processo_documento | Descrição | Bin | Storage | cert_chain |
|---|---|---|---|---|
| 9191354 | AR CITAÇÃO/INTIMAÇÃO S. S. COSTA EXTINTORES LTDA (juntado 04/12/2015) | 9158813 | fd308136b7b613e84254d8fc7f118882a8cb587a | cadeia preenchida |
| 9976234 | AR CITAÇÃO ST EQUIPAMENTOS LTDA (juntado 02/02/2016) | 9934752 | 4447df792e79b9b23983d253a5f209f8d2d34018 | `bogusData` |

- Ambos: PDF, `in_binario = true`, `in_valido = true`, `ds_assinatura_cms = true`, digest MD5,
  assinante id_pessoa 102478 (Ligia Patricia Gomes da Silva).
- O segundo documento também falharia depois do primeiro. Corrigir só o primeiro não basta.
- Os demais documentos do processo têm assinatura preenchida e passam.

Esse padrão (`ds_assinatura` vazio com CMS = true) consta no steering `pje-assinatura-documentos`
como normal, mas na remessa interna sem conteúdo ele gera este erro.

## Query de diagnóstico (entrada: NPU)

Tabela de assinaturas fica no schema `client`: `client.tb_proc_doc_bin_pess_assin`.
Sempre filtrar por processo; a consulta na base inteira dá timeout.

```sql
SELECT pd.id_processo_documento, pd.ds_processo_documento, pd.in_ativo, pd.dt_juntada,
       b.id_processo_documento_bin, b.ds_extensao, b.in_binario, b.nr_tamanho, b.nr_documento_storage,
       a.id_processo_doc_bin_pessoa, a.ds_nome_pessoa, a.dt_assinatura, a.ds_algoritmo_digest,
       a.ds_assinatura_cms,
       LENGTH(COALESCE(a.ds_assinatura, '')) AS tam_ds_assinatura,
       CASE WHEN a.ds_cert_chain = 'bogusData' THEN 'bogusData' ELSE 'cadeia preenchida' END AS situacao_cert_chain
FROM core.tb_processo p
JOIN core.tb_processo_documento pd ON pd.id_processo = p.id_processo
JOIN core.tb_processo_documento_bin b ON b.id_processo_documento_bin = pd.id_processo_documento_bin
JOIN client.tb_proc_doc_bin_pess_assin a ON a.id_processo_documento_bin = b.id_processo_documento_bin
WHERE p.nr_processo = :npu
  AND a.ds_assinatura_cms = true
  AND LENGTH(COALESCE(a.ds_assinatura, '')) = 0
ORDER BY pd.id_processo_documento;
```

## Descartado

- Falha de storage ou binário corrompido: o binário existe (198577 e 201597 bytes) e abre no PJe.
- `Processo ... não encontrado!` no 2G: consulta prévia da remessa, não é falha.
- `Criador estava nulo`, `CertificateParsingException ... raw key data not recognised` (CA com chave
  EdDSA no JDK 8), `IJ030040` e `parametro ... não está configurado`: ruído, o processamento segue.
- Correção só por dados: apagar o registro de assinatura não resolve (cai no mesmo ramo com
  `bytes == null`). Preencher `ds_assinatura` exigiria assinatura válida e não foi testado.

## Perguntas em aberto (aguardando suporte)

1. O PDF dos dois documentos tem assinatura digital embutida de verdade? (abrir no leitor de PDF)
2. Qual rotina ou fluxo gerou registros com `ds_assinatura` vazio, CMS = true e, em um caso, `bogusData`
   (mesma pessoa, 12/2015 e 02/2016)? Migração, digitalização de AR, carga em lote?
3. Quantos documentos têm esse padrão em produção? Precisa de recorte por data ou faixa de
   `id_processo_doc_bin_pessoa` por causa do timeout.
4. `isBaseBinariaUnificada()` está ativo em produção e o 2G lê o mesmo storage do 1G?

## Opções de correção de código (não aplicada)

1. No 2G (v222 e v223), quando `bytes == null` e houver `nr_documento_storage` com base binária
   unificada, carregar o PDF via `DocumentoBinManager.getData` antes de extrair as assinaturas.
   É a mais fiel ao desenho da remessa.
2. Se o 2G não alcançar o storage do 1G, com `bytes == null` pular a extração PAdES e manter
   `valido` conforme o documento de origem. Altera regra de validade da assinatura; decidir antes.
3. Em qualquer caso, trocar o NPE por mensagem clara (ex.: conteúdo do documento X não recebido) e
   logar a `IOException` engolida em `ProjetoUtil.converterParaBytes(DataHandler)`.

Arquivos envolvidos (v222 e v223 têm cópias): `DocumentoProcessualParaProcessoDocumentoBinConverter`
(linhas ~126, ~497, ~722, ~751), `ProcessoDocumentoParaDocumentoConverter`
(`carregarConteudoDocumentosRemessa`), `IntercomunicacaoUtil` (linhas ~327 a 333, ~395),
`ProjetoUtil.converterParaBytes`. Arquivos `.java` seguem `editar-arquivos-iso8859`.

## Próximos passos

- Receber as respostas do suporte (perguntas 1 a 4) e decidir entre correção de código e tratamento
  caso a caso.
- Se for código: confirmar antes que o 2G enxerga o storage do 1G, implementar a opção 1 (ou 2) nas
  duas versões e testar com os documentos 9191354 e 9976234.
- Nenhuma alteração de código foi feita. Os dados de `ds_assinatura` dos dois documentos foram ajustados pelo Klinger
  em produção (ver fase 2); `ds_cert_chain` do 9976234 continua `bogusData`.
