---
inclusion: manual
---

# Duplicação de Documento na Tarefa "Confirmar Sentença" (Sentença/Despacho duplicado, mesmo bin)

> Documento de investigação. NÃO contém solução aplicada — registra o diagnóstico,
> os dados do banco e os pontos de breakpoint para depurar o fluxo de assinatura.
> Abordagens anteriores (dedupe no fluxo MNI por `nr_documento_storage`, e guarda
> `documentoPertenceTarefaCorrente` no `ProcessoHome`) foram **descartadas/revertidas**
> pelo desenvolvedor por não resolverem e mexerem em código demais.

## Sintoma

Ao confirmar/assinar uma sentença na tarefa jBPM **"Confirmar Sentença"**, são criados
**dois** `ProcessoDocumento` apontando para o **mesmo** `id_processo_documento_bin` e o
**mesmo** `id_jbpm_task`. Um registro fica "completo" e o outro "incompleto" (campos
descritivos vazios).

## Evidência (processo 0005650-60.2025.8.17.2990, bin 249424840, tipo 62 = Sentença)

| campo | 256634196 (1º) | 256634198 (2º) |
|---|---|---|
| `dt_inclusao` | 2026-09-30 12:10:52.469 (ANTES) | 2026-09-30 12:11:25.014 (DEPOIS) |
| `dt_juntada` | 12:11:25.153 (DEPOIS) | 12:11:25.014 (ANTES) |
| `id_jbpm_task` | 7938632284 | 7938632284 (igual) |
| `id_processo_documento_bin` | 249424840 | 249424840 (igual) |
| `id_usuario_inclusao` | 695883 | 695883 |
| `id_usuario_alteracao` | 695914 | 695914 |
| `id_usuario_juntada` | 695883 | **(vazio)** |
| `ds_nome_usuario_inclusao` | MARCOS ANTONIO TENORIO | **(vazio)** |
| `ds_nome_papel` | Magistrado | **(vazio)** |
| `ds_nome_usuario_alteracao` | MARCOS ANTONIO TENORIO | **(vazio)** |
| `ds_nome_localizacao` | Sexta Vara Cível da Comarca de Olinda | **(vazio)** |
| `ds_localizacao_usuario_juntada` | Magistrado | **(vazio)** |
| `dt_alteracao` | 12:11:25.311 | **(vazio)** |
| `in_tipo_origem_juntada` | I | (preenchido) |

### Observação-chave do desenvolvedor
- **256634196** foi criado primeiro (`dt_inclusao` menor) mas sua `dt_juntada` é **posterior**.
- **256634198** foi criado depois (`dt_inclusao` maior) mas sua `dt_juntada` é **anterior**.
- Os dois nascem praticamente no mesmo instante (12:11:25) → mesma transação/flush da assinatura.

### Query de diagnóstico usada
```sql
select id_processo_documento_bin, dt_juntada, *
from core.tb_processo_documento tpd
where tpd.id_tipo_processo_documento = 62
  and id_processo_documento_bin = 249424840
  and tpd.id_processo = (SELECT p.id_processo FROM core.tb_processo p
                         WHERE p.nr_processo = '0005650-60.2025.8.17.2990');
```

### Query para varrer todos os duplicados do processo (mesmo bin, >1 doc ativo)
```sql
SELECT pd.id_processo_documento_bin, count(*) qtd,
       string_agg(pd.id_processo_documento::text, ', ' ORDER BY pd.id_processo_documento) ids
FROM core.tb_processo_documento pd
WHERE pd.id_processo = (SELECT p.id_processo FROM core.tb_processo p
                        WHERE p.nr_processo = '0005650-60.2025.8.17.2990')
  AND pd.in_ativo = true
GROUP BY pd.id_processo_documento_bin
HAVING count(*) > 1;
```

## Diagnóstico técnico

- `id_instancia_origem` está **null** em todas as linhas → NÃO é o fluxo de intercomunicação
  (MNI). É o fluxo **local** de assinatura/juntada na tarefa jBPM.
- O registro "incompleto" (256634198) tem os `ds_nome_*` vazios porque passou por
  `DocumentoJudicialService.preencherDocumento(...)` **com `pessoa`/`localizacao`/`papel`
  nulos** (esses campos só são setados quando os parâmetros não são nulos — ver abaixo),
  ou por um caminho de finalização que não recebeu esses dados.
- Conclusão: **há dois caminhos de criação/finalização do documento na mesma ação de
  confirmar/assinar a sentença** — um completo e um "cru" sobre o mesmo bin.

## Mapa do fluxo (arquivos e linhas — checkout c:\devTJPE\pje)

### 1) ProcessoHome.java — `br/com/infox/ibpm/home/ProcessoHome.java`
- `salvarProcessoDocumentoFluxo(value, idDoc, assinado, label, taskId)` (público, ~443) →
  `setTaskInstanceId(taskId)` → chama o privado (~454).
- Privado `salvarProcessoDocumentoFluxo(...)` (~454):
  - ramo `processoDocumento == null` → `inserirProcessoDocumentoFluxo(value, label, assinado)` (~463)
  - ramo `else` (documento já existe) → `if (isDocumentoAssinado(idDoc)) { inserirProcessoDocumentoFluxo(...) }` (~481)
  - se `result == 0` → `atualizarProcessoDocumentoFluxo(value, idDoc, assinado)` (~485)
- `atualizarProcessoDocumentoFluxo(value, idDoc, assinado)` (~590): atualiza o doc existente
  (seta `usuarioAlteracao`, `dataAlteracao`, assinatura). NÃO cria registro novo.
- `inserirProcessoDocumentoFluxo(txt, label, assinado)` (~704): CRIA doc novo "completo"
  (`usuarioInclusao`, `usuarioAlteracao`, `dataInclusao`, `idJbpmTask`) e chama
  `documentoJudicialService.finalizaDocumento(doc, processoTrf, doc.getIdJbpmTask(), true)` (~741).
- `inserirProcessoDocumentoFluxoAssinatura(value, label, assinado)` (~765): cria `new
  ProcessoDocumentoBin()` + `new ProcessoDocumento()` e chama
  `documentoJudicialService.finalizaDocumentoAssinatura(...)`.

### 2) DocumentoJudicialService.java — `br/jus/cnj/pje/nucleo/manager/DocumentoJudicialService.java`
- `finalizaDocumento(FinalizaDocumentoFiltroDto filtro)` (~898):
  - `preencherDocumento(...)` (~903 chama; definição ~926)
  - `persist(...)` (~903)
  - se `updateBin` → `finalizaProcessoDocumentoBin(...)`
  - se `isJuntar() && status==D && dataJuntada==null && assinado` →
    `registrarJuntadaDocumento(...)` + `merge` (~911-914)
- `preencherDocumento(pd, processo, idTaskInstance, substituirNome, p, loc, papel)` (~926):
  - só seta `nomeUsuarioAlteracao` se `p != null`
  - só seta `nomeLocalizacao` se `localizacaoUsuario != null`
  - só seta `nomePapel` se `papelUsuario != null`
  - **>>> é AQUI que os `ds_nome_*` ficam vazios quando p/loc/papel vêm nulos <<<**
- `registrarJuntadaDocumento(pd, p, loc, papel)` (~972): `pd.setDataJuntada(new Date())` (~975)
  + `configurarNomeUsuarioJuntada(...)`.
- Outros `setDataJuntada`: linhas ~2388 e ~2408 (outros caminhos de juntada).
- `finalizaDocumentoAssinatura(...)` (~1030).
- `juntarDocumento(idProcessoDocumento, jbpmTask, ...)` (~1342 / ~1357).

## ONDE COLOCAR OS BREAKPOINTS (ordem recomendada)

Tarefa: **"Confirmar Sentença"**. Objetivo: descobrir qual caminho cria o 2º `ProcessoDocumento`.

### Breakpoints primários (decisão inserir vs atualizar) — ProcessoHome.java
1. `salvarProcessoDocumentoFluxo` privado:
   - linha ~463 `result = inserirProcessoDocumentoFluxo(value, label, assinado);` (ramo doc==null)
   - linha ~481 `if (assinaturaDocumentoService.isDocumentoAssinado(idDoc) ...)` e o
     `inserirProcessoDocumentoFluxo(...)` dentro do if
   - linha ~485 `atualizarProcessoDocumentoFluxo(value, idDoc, assinado);`
   - Inspecionar: `idDoc`, `getTaskInstanceId()`, `processoDocumento.getIdJbpmTask()`,
     `isDocumentoAssinado(idDoc)`. Ver quantas vezes o método é chamado nessa ação.

### Breakpoints na criação — ProcessoHome.java
2. `inserirProcessoDocumentoFluxo` (~704):
   - ~717 `ProcessoDocumento doc = documentoJudicialService.getDocumento();`
   - ~741 `documentoJudicialService.finalizaDocumento(doc, processoTrf, doc.getIdJbpmTask(), true);`
   - Inspecionar: `doc.getIdProcessoDocumento()`, `doc.getProcessoDocumentoBin().getIdProcessoDocumentoBin()`.

### Breakpoint na finalização/juntada (MAIS IMPORTANTE) — DocumentoJudicialService.java
3. `finalizaDocumento(FinalizaDocumentoFiltroDto)` (~898):
   - ~903 `preencherDocumento(...)` → ENTRAR (step into)
   - ~903 `this.persist(...)`
   - ~911 bloco `if (filtro.isJuntar() && ... dataJuntada==null && assinado)` →
     `registrarJuntadaDocumento(...)`
4. `preencherDocumento(...)` (~926): avaliar `p`, `localizacaoUsuario`, `papelUsuario`.
   - **Se vierem NULL → esse é o caminho que gera o registro "incompleto" (256634198).**
5. `registrarJuntadaDocumento(...)` (~972, `setDataJuntada` ~975): confirmar qual dos
   dois documentos recebe a juntada e em que ordem (explica dt_juntada invertida).

### Dica de condição de breakpoint
Para não parar em todo documento, usar breakpoint condicional por tipo de documento
(sentença = tipo 62) ou pela task:
- condição sugerida: `getTaskInstanceId() == 7938632284L` (ajustar para a task do teste),
  ou no service: `processo != null && pd != null` e observar o tipo.

## Ideia do desenvolvedor para a solução (a validar depois)
Fazer uma **validação dos campos vazios** para identificar/evitar o registro incompleto:
`id_usuario_alteracao`, `ds_nome_usuario_inclusao`, `ds_nome_papel`,
`ds_nome_usuario_alteracao`, `ds_nome_usuario_exclusao`, `ds_nome_localizacao`,
`dt_alteracao`, `id_usuario_juntada`, `ds_localizacao_usuario_juntada`,
`in_tipo_origem_juntada`. A hipótese é que o registro duplicado é justamente o que
nasce com esses campos vazios (criado por `preencherDocumento` com pessoa/localização/
papel nulos). Confirmar na depuração QUAL caminho cria esse registro antes de decidir
onde aplicar a validação/guarda.

## Encoding / processo
- Arquivos `.java` do PJe são **ISO-8859-1** com CRLF. Editar via programa Java auxiliar
  com `Charset.forName("ISO-8859-1")`; nunca com ferramenta que trate como UTF-8.
- Há dois checkouts: `c:\dev\pje` (workspace do editor) e `c:\devTJPE\pje` (compila/roda).
  As linhas citadas referem-se ao conteúdo atual; confira o checkout antes de editar.
- Não commitar/pushar sem pedido explícito.

## ATUALIZAÇÃO — elo que faltava: TaskInstanceHome (ponto de entrada da tarefa)

O documento é disparado pela tarefa jBPM via `TaskInstanceHome.java`
(`br/com/infox/ibpm/jbpm/TaskInstanceHome.java`):

- `update()` (~365) → `processarVariaveis(list)` (~380).
- `processarVariaveis(list)` (~380): faz `for (VariableAccess variavel : list)` (~382).
  Se a tarefa "Confirmar Sentença" tiver **mais de uma variável de editor**, o documento
  pode ser processado mais de uma vez → candidato a gerar o 2º registro.
- `processarEditor(variavel, ...)` (~400):
  - `Long idMinutaElaboracao = JbpmUtil.instance().recuperarIdMinutaEmElaboracao(taskInstance);`
  - se `idMinutaElaboracao != null && isDocumentoAssinado(idMinutaElaboracao)` → deleta a
    variável MINUTA_EM_ELABORACAO e `return true` (não cria).
  - senão `idDoc = idMinutaElaboracao`.
  - se `idDoc == null`: `idDoc = ProjetoUtil.converterParaLong(taskInstance.getVariable(mappedName))`
    (~413); se esse `idDoc` já estiver assinado → `return false` (não cria).
  - `processarDocumentoDoEditor(variavel, typeVariavel, valueVariavel, idDoc)` (~425).
- `processarDocumentoDoEditor(...)` (~461): chama
  `ProcessoHome.instance().salvarProcessoDocumentoFluxo(value, idDoc, assinar, tipo, getTaskId())` (~468).

### Hipótese causal (a confirmar na depuração)
Na tarefa "Confirmar Sentença", o `idDoc` resolvido em `processarEditor` (~413) NÃO aponta
para o `ProcessoDocumento` da sentença já assinada (a variável do editor diverge da
MINUTA_EM_ELABORACAO). Com `idDoc` divergente/null, `salvarProcessoDocumentoFluxo` cai no
ramo de **inserção** e cria um 2º documento sobre o mesmo bin.

### BREAKPOINT-CHAVE
`TaskInstanceHome.processarEditor`, linha ~413:
`idDoc = ProjetoUtil.converterParaLong(variable);`
→ comparar `idDoc` com o id do ProcessoDocumento da sentença já assinada (256634196).
Também inspecionar `idMinutaElaboracao` (~402) e o nº de iterações do `for` em
`processarVariaveis` (~382).

### Ordem prática de depuração
1. `TaskInstanceHome` ~382 (loop de variáveis), ~402 (idMinutaElaboracao), ~413 (idDoc),
   ~425 (chamada final).
2. `ProcessoHome` ~461 (findById), ~463/~481 (inserir), ~485 (atualizar).
3. `DocumentoJudicialService` ~903 (preencherDocumento → step into ~926; ver p/loc/papel
   nulos), ~975 (setDataJuntada).

## ATUALIZAÇÃO FINAL — causa confirmada (NÃO passa por salvarProcessoDocumentoFluxo)

Confirmado pelo desenvolvedor: o fluxo da tarefa "Confirmar Sentença" **NÃO** entra em
`ProcessoHome.salvarProcessoDocumentoFluxo` nem em `inserirProcessoDocumentoFluxo`.
A investigação (context-gatherer) mostrou que o documento nasce pelo caminho de
**assinatura/juntada** do `DocumentoJudicialService`, e que há **DOIS caminhos** finalizando
o MESMO `ProcessoDocumentoBin` na mesma ação:

- **Registro "completo" (ex.: 256634196):** `DocumentoJudicialService.juntarDocumento(...)`
  (~1348) → `finalizaDocumento(DTO)` → `preencherDocumento` com pessoa/localização/papel =
  **SISTEMA** (usuário sistema / papel SISTEMA / localização tribunal). Provavelmente
  disparado pelo ActionHandler da transição da tarefa, definido no **XML de fluxo gravado no
  BANCO** (tb_fluxo/jbpm) — não há .jpdl.xml nem classe ActionHandler no repositório.
- **Registro "cru" (ex.: 256634198):** assinatura do magistrado → `gravarAssinatura` (~2230)
  / `assinarDocumento` (~3434) → `ProcessoDocumentoHome.signDocumento` (~1813) →
  `finalizaDocumento(..., pessoa, false)` overload 8-arg (~979) → `preencherDocumento`.
  Aqui `localizacao`/`papel` vêm de `Authenticator.getLocalizacaoAtual()/getPapelAtual()`,
  que retornam **null** no contexto de execução → `ds_nome_*` vazios.

Os dois apontam ao mesmo bin porque `persist(...)` (~469) adiciona o pd novo (id==0) à
coleção do processo e reaproveita o mesmo `ProcessoDocumentoBin`.

### Ponto comum = onde a defesa foi colocada
Ambos os caminhos convergem para **`finalizaDocumento(FinalizaDocumentoFiltroDto)`**
(DocumentoJudicialService ~898) → `preencherDocumento` → `persist`. É o único ponto comum,
por isso a guarda foi aplicada ali.

## SOLUÇÃO APLICADA (forma defensiva) — DocumentoJudicialService.java (checkout c:\devTJPE\pje)

1. No início de `finalizaDocumento(FinalizaDocumentoFiltroDto filtro)`:
   ```java
   ProcessoDocumento documentoExistenteMesmoBin = recuperarDocumentoAtivoMesmoBinMesmaTask(filtro.getPd());
   if (documentoExistenteMesmoBin != null) {
       return documentoExistenteMesmoBin;   // reaproveita; nao cria/persiste o 2o registro
   }
   ```
2. Novo método privado `recuperarDocumentoAtivoMesmoBinMesmaTask(ProcessoDocumento pd)`:
   - só atua se `pd` é novo (`getIdProcessoDocumento() == 0` — tipo é `long` primitivo!) e o
     bin já está persistido (`bin.getIdProcessoDocumentoBin() != null`);
   - busca `getProcessoDocumentoDAO().findByProcessoDocumentoBin(bin)` e procura um
     `ProcessoDocumento` ATIVO já persistido;
   - se `pd.getIdJbpmTask() != null`, exige mesma task (`equals`); senão, basta um ativo
     existente no mesmo bin;
   - retorna o existente ou null.

Resultado: o SEGUNDO caminho a executar (seja o cru da assinatura, seja a juntada do
sistema) encontra o documento já criado pelo primeiro e **reaproveita** em vez de inserir
um duplicado.

### Observações importantes
- Só foi alterado `DocumentoJudicialService.java`. A guarda no `ProcessoHome` (Camada 1) foi
  **descartada e revertida** (não está no caminho).
- `getIdProcessoDocumento()` é `long` primitivo → NÃO comparar com null.
- Arquivo tem line-endings MISTOS (há `\r` em partes, mas o trecho alterado usa LF). Anchors
  de múltiplas linhas com tab FALHAM; usar **anchors de linha única** ao editar via programa
  Java ISO-8859-1.
- **BUILD SUCCESS** confirmado (`mvn -o -DskipTests compile -pl pje-web -am`).
- Nenhum commit/push feito.

### Limitação / ponto a validar no teste
A defesa depende de o PRIMEIRO caminho já ter persistido o `ProcessoDocumento` (com id != 0)
e o vínculo bin→documento estar visível na consulta quando o SEGUNDO caminho roda. Se os
dois caminhos rodarem na MESMA transação sem flush intermediário, `findByProcessoDocumentoBin`
pode não enxergar o primeiro ainda. Nesse caso, avaliar um flush após o 1o persist OU mover a
guarda para considerar também o cache de 1o nível. Validar no ambiente: confirmar que, ao
confirmar a sentença, passa a existir apenas 1 `ProcessoDocumento` ativo por bin. Query:
```sql
SELECT pd.id_processo_documento_bin, count(*) qtd
FROM core.tb_processo_documento pd
WHERE pd.id_processo = (SELECT p.id_processo FROM core.tb_processo p WHERE p.nr_processo = :npu)
  AND pd.in_ativo = true
GROUP BY pd.id_processo_documento_bin HAVING count(*) > 1;
```
