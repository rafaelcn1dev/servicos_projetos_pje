---
inclusion: manual
---

# Mantis 0180985 - Preparar comunicacao: "Houve um erro ao tentar gravar. dao.sgbd.error.detachedObject"

## Sintoma

Na tarefa "Preparar comunicacao" (`Processo/movimentar.seam`), ao clicar em
"Assinar digitalmente", aparece `Houve um erro ao tentar gravar ... dao.sgbd.error.detachedObject`
e "Falha na transacao". O erro se repete em toda tentativa, para qualquer usuario, naquela tarefa.
Exemplo: ExFis 0028027-61.2023.8.17.3130 (Fazenda Publica de Petrolina), tarefa jBPM 7264177564.

## Stack (resumo)

`PreparaAtoComunicacaoAction.finalizarMultiplos` -> `AtoComunicacaoService.finalizarAtosComunicacao`
-> `finalizarAtoComunicacao` (~1257) -> `DocumentoJudicialService.finalizaDocumento` (~903)
-> `persist` (~500) -> `ProcessoDocumentoBinManager.persist` -> `BaseDAO.persist`.
Causa: `PersistentObjectException: detached entity passed to persist: ProcessoDocumentoBin`.
`PJeDAOExceptionFactory` (~104) traduz para `dao.sgbd.error.detachedObject`.

## Causa

O problema esta nos dados da tarefa (variavel jBPM envenenada). Nao e bug de todo processo.

1. Uma tentativa de assinatura falha no meio de `finalizarAtoComunicacao`. O `persist` ja tinha
   gerado ids (sequence) para o `ProcessoDocumentoBin` e o `ProcessoDocumento` do ato. O rollback
   desfaz o banco, mas os objetos em memoria ficam com os ids.
2. Sem sair da tarefa, o usuario navega ("Anterior", "Proximo", vincular documentos, remover
   destinatario). Esses caminhos chamam `consolidaAtosComunicacao()`, que serializa o
   `ProcessoExpediente` inteiro em `prepararAto:mapaExpedientes<idTask>` com os ids fantasmas.
3. Toda tentativa seguinte le o expediente com o bin ja tendo id, que nao existe no banco.
   O `persist` falha com "detached entity".

Se o usuario sair da tarefa logo apos a falha, a variavel fica com o estado anterior (sem ids)
e o problema nao aparece. Por isso o erro e raro.

No caso real, o blob guardava bin 234643468 (`dataAssinatura` 25/05/2026 16:31) e
ProcessoDocumento 241276178. Nenhum dos dois existe em `tb_processo_documento_bin` /
`tb_processo_documento`. A falha original de 25/05 nao foi investigada (sem log).

## Como diagnosticar

| Passo | Consulta / acao |
|---|---|
| Tarefa aberta | `jbpm_taskinstance` por `procinst_` do processo (via `jbpm_variableinstance` name_='processo', longvalue_=id_processo), `name_` "Preparar comunicacao", `end_` nulo |
| Variavel | `jbpm_variableinstance` name_ = `prepararAto:mapaExpedientes<idTask>` -> `bytearrayvalue_` |
| Blob | `jbpm_byteblock` processfile_ = bytearrayvalue_; procurar a classe `ProcessoDocumentoBin` e ler `idProcessoDocumentoBin` (Long serializado, 8 bytes apos `sq\000~\000 `) |
| Confirmar fantasma | `select 1 from tb_processo_documento_bin where id_processo_documento_bin = <id>` sem retorno |

Reproduz em ambiente local apontando para o banco de homologacao.

## Contorno (validado)

Remover o destinatario na aba de destinatarios e inclui-lo de novo. `getAtoComunicacao()` cria
expediente e documento novos, sem id. Refazer endereco, prazo, meio, texto do ato e vinculos e
assinar. A usuaria assinou com sucesso apos o contorno, sem alteracao de codigo.

## Codigo

Nada alterado. Uma recarga do bin por `findById` no ramo `!getDocumentoExistente()` de
`finalizarAtosComunicacao` foi testada e descartada: com id fantasma o `findById` devolve `null`,
e o `ProcessoDocumento` do ato tambem tem id fantasma.

Se o problema voltar a ocorrer com frequencia, a correcao pontual seria no `catch` de
`finalizarMultiplos`: desfazer os ids atribuidos na tentativa que falhou (bin, documento do ato,
expediente e filhos) antes de qualquer nova consolidacao.

## Relacionados

- `problemas-recorrentes.md` (entidades detached vindas de variaveis jBPM)
- `editar-arquivos-iso8859.md` (encoding ao editar os .java)
