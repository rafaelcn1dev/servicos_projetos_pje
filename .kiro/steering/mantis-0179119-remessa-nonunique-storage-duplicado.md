---
inclusion: manual
---
# Mantis 0179119 - Remessa 1G -> 2G: "result returns more than one elements" (CODE DEFAULT)

Status na análise: TO-DO, sem responsável. Nenhum código foi alterado (decisão do desenvolvedor).
Atualização: o usuário confirmou que o documento aparece no PJe mas não abre (binário corrompido/
ausente). Orientado a excluir (e reanexar, se necessário) e refazer a remessa. Aguardando retorno.

## Problema

Processo `0001593-16.2019.8.17.3020` (1ª Vara Cível de Ouricuri). Na tarefa "Remeter para
instância superior" aparece `dao.sgbd.error.codeDefault ... result returns more than one elements`.
Só reproduz em PROD e no nó isolado; em 1GT2 e T01 a remessa funciona.

## Fluxo do erro

1. 2G: `DocumentoProcessualParaProcessoDocumentoBinConverter.obterTamanhoArquivo` lê o storage
   `dcef5791a3536d25c36d30bff56c51646e1f832b` e recebe `HttpException 404 Recurso não encontrado`
   (via `DocumentoBinManager.getData`). A entrega falha com "Não foi possível recuperar o documento
   do storage (...)".
2. 1G: `IntercomunicacaoRemessaHome.enviarProcesso()` detecta a mensagem, extrai o hash
   (`extrairNrStorage`) e chama `ProcessoDocumentoDAO.findByNrDocumentoStorage(hash)` para montar a
   mensagem "documento X está corrompido".
3. `findByNrDocumentoStorage` usa `getSingleResult()` e só trata `NoResultException`. Com 2 registros
   lança `NonUniqueResultException`, que o `PJeDAOInterceptor` converte em `PJeDAOException`.

## Causas

| # | Causa | Situação |
|---|-------|----------|
| 1 | Binário `dcef5791...` ausente/corrompido no storage (404 no 2G) | Confirmado pelo usuário: o documento aparece no PJe, mas não abre |
| 2 | Query não prevê hash repetido; esconde a mensagem amigável | Confirmado no código e no banco |

O erro exibido (causa 2) só mascara a causa 1. Corrigir a query não faz a remessa passar.
Hash repetido é normal: o storage é endereçado por conteúdo (mesmo arquivo anexado 2x = mesmo hash).

## Dados em PROD (base `pje_jud1g_p`)

Hash `dcef5791...` em dois documentos do `id_processo = 2601306`:

| id_processo_documento | bin | in_ativo | dt_inclusao | nm_arquivo |
|---|---|---|---|---|
| 64650771 | 63449534 | false | 2020-07-14 13:26 | `emilia santos vieira  contrato 3.pdf` (2 espaços) |
| 64651374 | 63451124 | true | 2020-07-14 13:39 | `emilia santos vieira contrato 3.pdf` |

Mesmo tamanho (1991612) e MD5 `9d4a339ccb9e90047420242159fa424c`. Outros anexos do processo também
repetem hash (teds, contrato 2, faturas, contestação, `34f7bdde...` de 44 bytes, `05fa81d1...`,
`060b7c36...`).

## Texto final da nota no Mantis (escrito pelo desenvolvedor)

Publicado em primeira pessoa e sem títulos (estilo em `mantis-modelo-nota-resposta`). Resumo do que
foi dito:

- Fluxo: 2G recebe 404 ao ler `dcef5791...`; o 1G chama `findByNrDocumentoStorage`, que gera o
  `NonUniqueResultException` (`dao.sgbd.error.codeDefault`) porque o hash está em dois documentos.
- Dados: 64650771 (inativo, 13:26) e 64651374 (ativo, 13:39), mesmo tamanho e MD5; hash repetido é
  esperado (storage por conteúdo); o problema é o binário indisponível.
- Confirmação com o Klinger: o 64651374 aparece no PJe, mas não abre.
- Orientação: Klinger repassa ao usuário para excluir o 64651374 com o perfil, reanexar se
  necessário, ou só excluir e refazer a remessa. O 64650771 já está inativo.
- Observação: os outros anexos também repetem hash; se mais objetos sumiram, a remessa pode falhar
  no próximo documento, com o mesmo tratamento.

## Query de diagnóstico (informar o número do processo)

Versão usada na nota (filtra pelo hash do erro; a variação por hashes repetidos fica comentada):

```sql
select pd.id_processo_documento, b.id_processo_documento_bin as bin, pd.in_ativo, pd.dt_inclusao,
       b.nm_arquivo, b.nr_documento_storage, b.nr_tamanho, b.ds_md5_documento
  from tb_processo p
  join tb_processo_documento pd on pd.id_processo = p.id_processo
  join tb_processo_documento_bin b on b.id_processo_documento_bin = pd.id_processo_documento_bin
 where p.nr_processo = '0001593-16.2019.8.17.3020'
   and b.nr_documento_storage = 'dcef5791a3536d25c36d30bff56c51646e1f832b'
 order by b.nr_documento_storage, pd.dt_inclusao;
```

Variação (todos os hashes repetidos do processo):

```sql
select pd.id_processo_documento, b.id_processo_documento_bin as bin, pd.in_ativo, pd.dt_inclusao,
       b.nm_arquivo, b.nr_documento_storage, b.nr_tamanho, b.ds_md5_documento
  from tb_processo p
  join tb_processo_documento pd on pd.id_processo = p.id_processo
  join tb_processo_documento_bin b on b.id_processo_documento_bin = pd.id_processo_documento_bin
 where p.nr_processo = '0001593-16.2019.8.17.3020'
   and b.nr_documento_storage in (
         select b2.nr_documento_storage
           from tb_processo_documento pd2
           join tb_processo_documento_bin b2
             on b2.id_processo_documento_bin = pd2.id_processo_documento_bin
          where pd2.id_processo = p.id_processo and b2.nr_documento_storage is not null
          group by b2.nr_documento_storage having count(*) > 1)
 order by b.nr_documento_storage, pd.dt_inclusao;
```

## Plano de resolução (sem alterar código)

1. Verificado com o usuário: o documento 64651374 aparece no PJe, mas ao clicar não exibe nada.
   Isso descarta problema só de configuração do nó isolado e indica binário perdido em PROD.
2. (Opcional) Infra procura/restaura o objeto `dcef5791...` (validar pelo MD5 acima). Remessa passa
   sem mexer em dados.
3. Caminho adotado: usuário (Magistrado) exclui o 64651374, reanexa o arquivo se necessário, e refaz a
   remessa. Se o documento não for necessário, apenas exclui e remete.
   Premissa não verificada: o 64650771 (inativo) não é enviado na remessa.
4. Antes de remeter, validar com a infra os demais hashes do processo; a remessa para no 1º falho.

Evitar: UPDATE direto em `tb_processo_documento_bin` (só com autorização, backup e registro no Mantis).

## Correção de código (não aplicada)

Em `ProcessoDocumentoDAO.findByNrDocumentoStorage` (~linha 1809): `setMaxResults(1)` e ordenar por
ativo desc, id desc. Só melhora a mensagem ao usuário. Confirmar o nome do atributo de `in_ativo`
na entidade antes de editar (arquivo ISO-8859-1, ver `editar-arquivos-iso8859`).

## Ruídos nos logs (não relacionados)

`ViewExpiredException` no Quadro de Avisos; `CertificateParsingException` EdDSA no
`CertificadoDigitalService.init` (ver `mantis-0177803-bouncycastle-mismatch-intercomunicacao`);
"documento de origem (PD) 49799039 não teve o criador cadastrado".

## Pendências

- Retorno do usuário após excluir (e reanexar) o 64651374 e refazer a remessa.
- Se a remessa falhar de novo com outro hash, tratar o novo documento do mesmo jeito.
- Descobrir por que o binário sumiu do storage (infra), pois outros anexos podem estar afetados.
- Confirmar de qual storage vem o 404 (1G ou 2G).
